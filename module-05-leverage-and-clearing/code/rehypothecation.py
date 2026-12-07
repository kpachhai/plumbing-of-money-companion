"""Lesson 13: rehypothecation - one bill, several claims on it."""

CHAIN = ["hedge fund", "prime broker", "repo desk", "money fund"]

def pledge_chain(holders: list) -> list:
    """Pass one T-bill down the chain, recording every claim created."""
    # TODO(you): return the list of (pledgor, pledgee) pairs as the bill moves
    # down `holders`: the first pledges to the second, the second to the
    # third, and so on. Each pair is a fresh claim on the same one bill.
    raise NotImplementedError

if __name__ == "__main__":
    claims = pledge_chain(CHAIN)
    assert len(claims) == 3, "three pledges along a four-party chain"
    for pledgor, pledgee in claims:
        print(f"{pledgor:>13} pledged it to {pledgee}")
    print(f"one T-bill, {len(claims)} claims on it, and only the last holder has it")
    assert claims[0][0] == "hedge fund" and claims[-1][1] == "money fund"
    print("nothing was forged and nobody lied: each pledge was legitimate, and the "
          "collateral is now promised to three parties at once")
