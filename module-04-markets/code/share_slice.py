"""Lesson 2: a share is a slice - of the votes, and of what is left over."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

SHARES = {"founder": 70, "fund": 20, "you": 10}
DIVIDEND = 50

def dividend_split(shares: dict, total: int) -> dict:
    """Split `total` among holders in proportion to shares held."""
    # TODO(you): return {holder: payout}, each holder's share of `total` in
    # proportion to their holding. The numbers here divide exactly; a real
    # registrar rounds and carries the remainder, which is its own headache.
    raise NotImplementedError

if __name__ == "__main__":
    world = World()
    alder = world.admit(Bank("Alder"))
    for who in ("firm", *SHARES):
        alder.open_deposit(who)
    world.endow("Alder", "firm", 1000)

    cash_before = sum(alder.balance(who) for who in ("firm", *SHARES))
    split = dividend_split(SHARES, DIVIDEND)
    assert sum(split.values()) == DIVIDEND, "a dividend distributes exactly itself"
    assert split == {"founder": 35, "fund": 10, "you": 5}, split

    for holder, amount in split.items():
        world.submit(amount, "Alder", "firm", "Alder", holder)
    assert world.settle() == 3
    world.assert_world()

    cash_after = sum(alder.balance(who) for who in ("firm", *SHARES))
    assert cash_after == cash_before, "the dividend moved money, it did not make any"
    assert alder.balance("firm") == 950 and alder.balance("you") == 5

    for holder, count in SHARES.items():
        print(f"{holder:8s} {count:>3} shares = {count / sum(SHARES.values()):>6.1%} "
              f"of the firm, {split[holder]:>3} of the dividend")
    print("the slice decides everything: your tenth of the firm is a tenth of "
          "the payout, and the firm is 50 poorer either way")
