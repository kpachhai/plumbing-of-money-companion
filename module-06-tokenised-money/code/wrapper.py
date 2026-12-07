"""Lesson 12: the token is a wrapper - and the wrapper can drift."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY

REAL_BOND = {"coupons_paid": [], "schedule": [1, 2, 3, 4]}

def servicing_feed(quarter: int, drop: int) -> bool:
    """The off-chain servicer reports a coupon - except the one it drops."""
    return quarter != drop

def run(drop: int) -> dict:
    """Wrap a bond in a token and drive four quarters through the feed."""
    chain = Ledger("token ledger")
    chain.open("wrapped bond", ASSET)
    chain.open("token holder", LIABILITY)
    chain.post([("wrapped bond", 1_000), ("token holder", 1_000)], memo="wrap")
    real_coupons, on_chain_coupons = 0, 0
    for quarter in REAL_BOND["schedule"]:
        real_coupons += 25          # the issuer really pays, every quarter
        # TODO(you): the on-chain record only learns about a coupon if the feed
        # reports it. Call servicing_feed(quarter, drop); when it returns True,
        # add 25 to on_chain_coupons. When it returns False, the money was
        # genuinely paid in the world and the token does not know.
        raise NotImplementedError
    return {"real": real_coupons, "on_chain": on_chain_coupons,
            "gap": real_coupons - on_chain_coupons}

if __name__ == "__main__":
    clean = run(drop=0)
    dropped = run(drop=3)
    assert clean["gap"] == 0, "with a working feed the token tells the truth"
    assert dropped["gap"] == 25, dropped
    print(f"feed working: real {clean['real']}, on chain {clean['on_chain']}, "
          f"gap {clean['gap']}")
    print(f"one quarter dropped: real {dropped['real']}, on chain {dropped['on_chain']}, "
          f"gap {dropped['gap']}")
    print("the token is only as truthful as the feed that updates it: tokenising changed "
          "how the claim moves, not what keeps it honest")
