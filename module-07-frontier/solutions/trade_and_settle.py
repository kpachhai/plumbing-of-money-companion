"""Project: trade, liquidate and settle across two ledgers.

Three artefacts in one seeded run: an AMM whose impermanent loss is measured
against simply holding, a liquidation engine driven through a gapping crash,
and a cash-for-bond delivery versus payment across two sovereign ledgers
that is proven both-or-neither under failure at every protocol step.
"""

import sys, pathlib, math, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

# ---------------------------------------------------------------- artefact 1
FEE = 0.003
START_CASH, START_BONDS = 1_000_000.0, 10_000.0

def amm_against_hold(path: list) -> dict:
    """Walk a price path, arbitraged at every step, and compare with holding."""
    cash, bonds, fees = START_CASH, START_BONDS, 0.0
    for external in path:
        k = cash * bonds
        target = math.sqrt(k * external)
        if target > cash:
            cash_in = (target - cash) / (1 - FEE)
            fees += cash_in * FEE
            cash = target
        else:
            fees += (cash - target) * FEE / (1 - FEE)
            cash = target
        bonds = k / cash
    final = path[-1]
    pool = cash + bonds * final
    hold = START_CASH + START_BONDS * final
    return {"pool": pool, "hold": hold, "fees": fees,
            "impermanent_loss": pool / hold - 1, "net_vs_hold": pool + fees - hold}

# ---------------------------------------------------------------- artefact 2
MAINTENANCE, INSURANCE_START = 0.05, 2_000.0
BOOK = [("t1", 40, 100.0, 900.0), ("t2", 25, 100.0, 700.0),
        ("t3", 60, 100.0, 1_100.0), ("t4", 15, 100.0, 500.0),
        ("t5", 80, 100.0, 1_300.0), ("t6", 30, 100.0, 850.0),
        ("t7", 50, 100.0, 950.0), ("t8", 20, 100.0, 640.0)]

def crash() -> list:
    return [100.0 - step for step in range(11)] + [72.0 - 0.5 * step for step in range(9)]

def liquidate() -> dict:
    positions = {n: (c, e, m) for n, c, e, m in BOOK}
    insurance, closed, adl, absorbed = INSURANCE_START, [], [], 0.0
    for price in crash():
        for name in list(positions):
            contracts, entry, margin = positions[name]
            equity = margin + contracts * (price - entry)
            if equity < MAINTENANCE * contracts * price:
                closed.append(name)
                del positions[name]
                if equity < 0:
                    owed = -equity
                    if owed > insurance:
                        adl.append(name)
                        owed = insurance
                    insurance -= owed
                    absorbed += owed
    return {"closed": closed, "insurance": insurance, "adl": adl, "absorbed": absorbed}

# ---------------------------------------------------------------- artefact 3
SECRET = b"the-preimage-only-the-buyer-knows"
DIGEST = hashlib.sha256(SECRET).hexdigest()

class Locked(Ledger):
    def __init__(self, name):
        super().__init__(name)
        self.locks = {}

    def lock(self, lock_id, holder, amount, expires_at):
        if "escrow" not in self.accounts:
            self.open("escrow", LIABILITY)
        self.post([(holder, -amount), ("escrow", amount)], memo=f"lock {lock_id}")
        self.locks[lock_id] = {"holder": holder, "amount": amount,
                               "expires_at": expires_at, "settled": False}

    def claim(self, lock_id, beneficiary, secret, now):
        lock = self.locks[lock_id]
        if lock["settled"] or now >= lock["expires_at"]:
            raise LedgerError("REFUSED: settled already, or too late")
        if hashlib.sha256(secret).hexdigest() != DIGEST:
            raise LedgerError("REFUSED: wrong secret")
        self.post([("escrow", -lock["amount"]), (beneficiary, lock["amount"])],
                  memo=f"claim {lock_id}")
        lock["settled"] = True

    def refund(self, lock_id, now):
        lock = self.locks[lock_id]
        if lock["settled"] or now < lock["expires_at"]:
            raise LedgerError("REFUSED: settled already, or too early")
        self.post([("escrow", -lock["amount"]), (lock["holder"], lock["amount"])],
                  memo=f"refund {lock_id}")
        lock["settled"] = True

def fresh_ledgers():
    cash = Locked("ledger A: cash")
    cash.open("reserve assets", ASSET)
    for who in ("buyer", "seller"):
        cash.open(who, LIABILITY)
    cash.post([("reserve assets", 10_000), ("buyer", 10_000)], memo="fund")

    bonds = Locked("ledger B: bonds")
    bonds.open("bonds in custody", ASSET)
    for who in ("buyer", "seller"):
        bonds.open(who, LIABILITY)
    bonds.post([("bonds in custody", 100), ("seller", 100)], memo="fund")
    return cash, bonds

STEPS = ["nothing yet", "cash locked", "bonds locked", "bonds claimed", "cash claimed"]

def settle_with_failure_after(step: int) -> str:
    """Run the protocol, stop after `step`, then let every party recover.

    Returns "both" or "neither"; anything else is a broken protocol.
    """
    cash, bonds = fresh_ledgers()
    if step >= 1:
        cash.lock("cash-leg", "buyer", 9_000, expires_at=20)
    if step >= 2:
        bonds.lock("bond-leg", "seller", 90, expires_at=10)
    if step >= 3:
        bonds.claim("bond-leg", "buyer", SECRET, now=5)
    if step >= 4:
        cash.claim("cash-leg", "seller", SECRET, now=6)

    # The secret is public once the bonds are claimed, so the seller takes the
    # cash whether or not the buyer helped. Whatever is still locked at its
    # deadline goes home. Only these two rules are needed.
    if step == 3:
        cash.claim("cash-leg", "seller", SECRET, now=6)
    for book, lock_id, deadline in ((bonds, "bond-leg", 11), (cash, "cash-leg", 21)):
        if lock_id in book.locks and not book.locks[lock_id]["settled"]:
            book.refund(lock_id, now=deadline)

    moved_cash = cash.balance("seller") == 9_000
    moved_bonds = bonds.balance("buyer") == 90
    cash.assert_balanced()
    bonds.assert_balanced()
    if moved_cash and moved_bonds:
        return "both"
    if not moved_cash and not moved_bonds:
        return "neither"
    return f"HALF DONE: cash {moved_cash}, bonds {moved_bonds}"

if __name__ == "__main__":
    print("1. the pool, against simply holding")
    trip = amm_against_hold([100, 120, 150, 120, 100])
    trend = amm_against_hold([100, 120, 150, 180, 200])
    print(f"   round trip: impermanent loss {trip['impermanent_loss']:>7.2%}, "
          f"fees {trip['fees']:>9,.0f}, net against holding {trip['net_vs_hold']:>+11,.0f}")
    print(f"   doubling:   impermanent loss {trend['impermanent_loss']:>7.2%}, "
          f"fees {trend['fees']:>9,.0f}, net against holding {trend['net_vs_hold']:>+11,.0f}")

    print("2. the crash, through the liquidation engine")
    engine = liquidate()
    print(f"   {len(engine['closed'])} of {len(BOOK)} positions closed; insurance "
          f"{INSURANCE_START:,.0f} -> {engine['insurance']:,.0f}; "
          f"auto-deleveraged {engine['adl']}")

    print("3. delivery versus payment, with failure injected at every step")
    outcomes = []
    for step, label in enumerate(STEPS):
        outcome = settle_with_failure_after(step)
        outcomes.append(outcome)
        print(f"   stopped after {label:<14}: {outcome}")

    assert trip["net_vs_hold"] > 0 and trend["net_vs_hold"] < 0, \
        "fees pay for a round trip and do not pay for a trend"
    assert len(engine["adl"]) == 1 and engine["insurance"] == 0.0, \
        "the fund is exhausted exactly once"
    assert all(o in ("both", "neither") for o in outcomes), \
        f"every injection point must end both or neither: {outcomes}"
    assert outcomes == ["neither", "neither", "neither", "both", "both"], outcomes
    print()
    print("traded, liquidated and settled across two ledgers that cannot see each "
          "other: five injection points, five clean endings, and not one half-done "
          "trade - which is the guarantee module 3 wanted and could not reach")
