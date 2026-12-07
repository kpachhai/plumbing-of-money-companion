"""Project: run a market - match, price and settle, end to end.

Every piece of this module, assembled and driven once: an order book that
matches by price and time, a pricer that converts price and yield in both
directions, and a settlement that moves cash and ownership as one act or
not at all. Self-contained on purpose - compact versions of the lesson
exercises live here so the project runs from this file alone.
"""
import random
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

# ---- the matching engine (lesson 11, compact) --------------------------

TAPE = [
    ("limit", "buy", 99.0, 50), ("limit", "buy", 100.0, 30),
    ("limit", "buy", 100.0, 20), ("limit", "sell", 101.0, 25),
    ("limit", "sell", 101.0, 35), ("limit", "sell", 102.0, 60),
    ("market", "buy", None, 50), ("market", "sell", None, 60),
]

def run_tape(tape: list) -> tuple:
    """Drive the book with the tape. Returns (book, trade log)."""
    book, trades, sequence = {"bids": [], "asks": []}, [], 0
    for kind, side, price, quantity in tape:
        if kind == "limit":
            entry = {"price": price, "quantity": quantity, "sequence": sequence}
            book["bids" if side == "buy" else "asks"].append(entry)
            sequence += 1
            book["bids"].sort(key=lambda o: (-o["price"], o["sequence"]))
            book["asks"].sort(key=lambda o: (o["price"], o["sequence"]))
            continue
        resting = book["asks"] if side == "buy" else book["bids"]
        left = quantity
        while left > 0 and resting:
            top = resting[0]
            take = min(top["quantity"], left)
            trades.append((top["price"], take))
            top["quantity"] -= take
            left -= take
            if top["quantity"] == 0:
                resting.pop(0)
    return book, trades

# ---- the pricer (lessons 6 to 8, compact) ------------------------------

def yield_to_price(face: float, coupon_rate: float, years: int, ytm: float) -> float:
    coupon = face * coupon_rate
    flows = [(y, coupon) for y in range(1, years)] + [(years, coupon + face)]
    return sum(amount / (1 + ytm) ** year for year, amount in flows)

def price_to_yield(face: float, coupon_rate: float, years: int, price: float) -> float:
    lo, hi = -0.99, 10.0
    while hi - lo > 1e-12:
        mid = (lo + hi) / 2
        if yield_to_price(face, coupon_rate, years, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

# ---- settlement: cash against ownership, both or neither ---------------

CUSTODY = {
    "csd": {"Broker A": 400, "Broker B": 600},
    "brokers": {"Broker A": {"alice": 160}, "Broker B": {"bob": 400, "bea": 200}},
}

def build_cash_world() -> World:
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 5_000)
    world.endow("Birch", "bob", 1_000)
    return world

def settle_dvp(world: World, custody: dict, trade: dict) -> None:
    """Move cash and ownership as one act. Validate BOTH legs first, so a
    trade that cannot complete changes nothing at all - module 3's rule,
    applied to cash against an asset rather than currency against currency.
    """
    cash = trade["quantity"] * trade["price"]
    buyer_bank = world.banks[trade["buyer_bank"]]
    held = custody["brokers"][trade["seller_broker"]].get(trade["seller"], 0)
    if buyer_bank.balance(trade["buyer"]) < cash:
        raise ValueError("REFUSED: the buyer cannot fund the cash leg")
    if held < trade["quantity"]:
        raise ValueError("REFUSED: the seller does not hold the shares")

    world.submit(int(cash), trade["buyer_bank"], trade["buyer"],
                 trade["seller_bank"], trade["seller"])
    world.settle()
    custody["brokers"][trade["seller_broker"]][trade["seller"]] -= trade["quantity"]
    custody["brokers"][trade["buyer_broker"]][trade["buyer"]] += trade["quantity"]
    if trade["seller_broker"] != trade["buyer_broker"]:
        custody["csd"][trade["seller_broker"]] -= trade["quantity"]
        custody["csd"][trade["buyer_broker"]] += trade["quantity"]
    world.assert_world()

# ---- the driver --------------------------------------------------------

def run_end_to_end() -> dict:
    """Match, price, settle. Returns a report the assertions below read."""
    # TODO(you): drive the whole market and fill in this report.
    #
    # 1. MATCH. Run the tape through run_tape(TAPE) and keep the trade log.
    #    Record it as "trades" and its total quantity as "traded_quantity".
    #
    # 2. PRICE. With rng = random.Random(17), price 50 bonds (face 100,
    #    coupon rng.uniform(0, 0.09), years rng.randint(1, 20), yield
    #    rng.uniform(0.005, 0.12)), convert each price back to a yield, and
    #    record the worst error as "pricing_error" and the count as
    #    "bonds_priced".
    #
    # 3. SETTLE. Build the cash world, snapshot alice's cash and the CSD
    #    balances, then settle this trade through settle_dvp:
    #      buyer alice (Broker A, banking at Alder), seller bob (Broker B,
    #      banking at Birch), 10 shares at 100.0.
    #    Record "cash_moved", "alice_shares", "bob_shares", "csd", and an
    #    "ownership_trail" of readable lines describing what moved where.
    #
    # 4. REFUSE. Attempt a second trade alice cannot fund (say 10,000
    #    shares at 100.0), catch the ValueError, and set "refused" True.
    #    Snapshot before and after to set "unchanged_after_refusal".
    raise NotImplementedError

if __name__ == "__main__":
    report = run_end_to_end()

    assert report["trades"] == [(101.0, 25), (101.0, 25), (100.0, 30),
                                (100.0, 20), (99.0, 10)], report["trades"]
    assert report["traded_quantity"] == 110, "50 bought, 60 sold"
    assert report["pricing_error"] < 1e-8, report["pricing_error"]
    assert report["cash_moved"] == 1_000
    assert report["alice_shares"] == 170 and report["bob_shares"] == 390
    assert report["csd"] == {"Broker A": 410, "Broker B": 590}
    assert report["refused"], "an unfundable trade must be refused, not half-done"
    assert report["unchanged_after_refusal"], \
        "and refusing must leave both the cash and the shares exactly as they were"

    print("trade log:", " ".join(f"{q}@{p:.2f}" for p, q in report["trades"]))
    print(f"bond pricer round-trip over {report['bonds_priced']} bonds: "
          f"worst error {report['pricing_error']:.2e}")
    print(f"settled 10 shares against {report['cash_moved']} of cash")
    for line in report["ownership_trail"]:
        print(f"  {line}")
    print("matched, priced, settled: the market ran end to end")
