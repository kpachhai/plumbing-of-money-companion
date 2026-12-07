"""Project: a stablecoin under stress - the module's machine, assembled and run.

A full issuer on the miniledger (segregated reserves, mint and burn holding the
1:1 invariant, the reserve-yield take), then six seeded peg paths: three reserve
compositions crossed with two redemption regimes.
"""

import sys, pathlib, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

PAR, DEPTH = 1.0, 2_000_000.0
ROUNDS, WEEKEND = 40, 20          # the gate lifts halfway through
BASE_CAPACITY = 60_000.0          # redemption a sound issuer can clear per round
PROMPT = 10                       # rounds within which a repair counts as prompt
SHORT_RATE = 0.04

COMPOSITIONS = {
    "all T-bills":           {"impairment": 0.00, "same_day": 1.00},
    "bills + bank deposits": {"impairment": 0.00, "same_day": 0.40},
    "impaired 10%":          {"impairment": 0.10, "same_day": 1.00},
}

class StablecoinIssuer:
    """Lesson 3's legal cage and lesson 6's mint-burn machine, in one object."""

    def __init__(self):
        self.book = Ledger("issuer group")
        self.book.open("spv reserves", ASSET)      # bankruptcy-remote, not the parent's
        self.book.open("issuer equity", LIABILITY)
        self.holders = []

    def open_holder(self, name: str) -> None:
        self.book.open(name, LIABILITY)
        self.holders.append(name)

    def supply(self) -> int:
        return sum(self.book.balance(h) for h in self.holders)

    def check(self) -> None:
        assert self.supply() == self.book.balance("spv reserves") \
            - self.book.balance("issuer equity"), "1:1 backing broken"
        self.book.assert_balanced()

    def mint(self, holder: str, amount: int) -> None:
        self.book.post([("spv reserves", amount), (holder, amount)], memo="mint")

    def burn(self, holder: str, amount: int) -> None:
        if self.book.balance(holder) < amount:
            raise LedgerError(f"REFUSED: {holder} holds {self.book.balance(holder)}")
        self.book.post([("spv reserves", -amount), (holder, -amount)], memo="burn")

    def accrue_yield(self, days: int, rate: float = SHORT_RATE) -> int:
        """The reserves earn; the holders do not. Lesson 4's whole business."""
        earned = round(self.book.balance("spv reserves") * rate * days / 365)
        self.book.post([("spv reserves", earned), ("issuer equity", earned)],
                       memo="reserve yield")
        return earned

def run_scenario(composition: dict, gated_weekend: bool, seed: int = 43) -> list:
    """Lesson 8's simulator, with the reserve composition setting the terms.

    `impairment` is what the reserves turned out not to be worth; `same_day` is
    the fraction of them that becomes cash fast enough to matter in a run.
    """
    rng = random.Random(seed)
    net_demand, path = -150_000.0, []
    floor = PAR * (1 - composition["impairment"])
    capacity = BASE_CAPACITY * composition["same_day"]
    for round_number in range(ROUNDS):
        price = PAR + net_demand / DEPTH
        path.append(price)
        window_open = not (gated_weekend and round_number < WEEKEND)
        if window_open and price < floor:
            net_demand += min(capacity, (floor - price) * DEPTH)
        net_demand += rng.uniform(-12_000, 6_000)
    return path

def recovery_round(path: list):
    """The first round after the start at which the price is back within a penny of par."""
    # TODO(you): walk the path from round 1 and return the index of the first
    # price above 0.99. Return None if it never gets back.
    raise NotImplementedError

def verdict(path: list, recovered) -> str:
    """Map a peg path onto the money market fund frame from lesson 16.

    Three outcomes, which are the three things that can happen to a fund holder:
      "paid at par"     - back to a dollar promptly; the holder barely noticed
      "paid, but late"  - back to a dollar, after a wait nobody agreed to
      "broke the buck"  - never back, because the assets are worth less than par
    """
    # TODO(you): a path that never recovered (recovered is None) broke the buck.
    # One that recovered within PROMPT rounds was paid at par. Anything else was
    # paid, but late.
    raise NotImplementedError

if __name__ == "__main__":
    issuer = StablecoinIssuer()
    for desk in ("desk-a", "desk-b"):
        issuer.open_holder(desk)
    for action, desk, amount in (("mint", "desk-a", 600_000), ("mint", "desk-b", 400_000),
                                 ("burn", "desk-a", 150_000), ("mint", "desk-b", 150_000)):
        getattr(issuer, action)(desk, amount)
        issuer.check()
    earned = issuer.accrue_yield(days=365)
    issuer.check()
    assert issuer.supply() == 1_000_000, issuer.supply()
    assert earned == 40_000, earned

    grid = {}
    for name, composition in COMPOSITIONS.items():
        for gated in (False, True):
            path = run_scenario(composition, gated)
            recovered = recovery_round(path)
            grid[(name, gated)] = (path, recovered, verdict(path, recovered))

    for (name, gated), (path, recovered, said) in grid.items():
        when = "never" if recovered is None else f"round {recovered}"
        print(f"{name:>22}  {'weekend gate' if gated else 'window open':<12}  "
              f"low {min(path):.4f}  close {path[-1]:.4f}  back to par {when:>8}  {said}")

    sound_open = grid[("all T-bills", False)]
    sound_gated = grid[("all T-bills", True)]
    slow_open = grid[("bills + bank deposits", False)]
    broken_open = grid[("impaired 10%", False)]
    broken_gated = grid[("impaired 10%", True)]

    assert sound_gated[0] and min(sound_gated[0]) < min(sound_open[0]), \
        "the gate sets the depth: the same reserves dip further when nobody can redeem"
    assert sound_gated[2] == "paid, but late", sound_gated[2]
    assert slow_open[1] > sound_open[1], \
        "the composition sets the speed: slow reserves take longer to repair the peg"
    assert sound_open[2] == slow_open[2] == "paid at par", \
        "both sound issuers with an open window repair the peg promptly"
    assert broken_open[2] == broken_gated[2] == "broke the buck", \
        "only impairment changes where the price ends up"
    assert abs(broken_open[0][-1] - 0.90) < 0.02, broken_open[0][-1]
    counts = {}
    for _, _, said in grid.values():
        counts[said] = counts.get(said, 0) + 1
    assert counts == {"paid at par": 2, "paid, but late": 2, "broke the buck": 2}, counts

    print()
    print("the gate sets how deep it goes, the reserve composition sets how long it "
          "takes to come back, and only impairment changes where it ends: four of the "
          "six runs pay a dollar in the end and two never can")
