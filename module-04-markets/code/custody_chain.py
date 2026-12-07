"""Lesson 3: where shares actually live - four ledgers, one holding."""

# The registrar's book: the company's own list of who owns its shares. It
# names ONE holder for the shares held through the market's plumbing.
REGISTRAR = {"CSD nominee": 1000, "founder": 500}

# The central securities depository's book: which broker holds how much of
# the block the registrar records in the nominee's name.
CSD = {"Broker A": 400, "Broker B": 600}

# Each broker's book: which of its customers is entitled to what.
BROKERS = {
    "Broker A": {"alice": 150, "amir": 250},
    "Broker B": {"bob": 400, "bea": 200},
}

def settle_trade(seller_broker: str, seller: str,
                 buyer_broker: str, buyer: str, quantity: int) -> None:
    """Move `quantity` shares from one customer to another, down the chain."""
    # TODO(you): two levels move and one does not.
    # 1. the brokers' books: seller down, buyer up;
    # 2. the depository's book: seller's broker down, buyer's broker up
    #    (skip this when both customers sit at the SAME broker - then the
    #    trade never leaves that broker's own book);
    # 3. the registrar: nothing. The company's list still names the nominee.
    raise NotImplementedError

def totals_agree() -> bool:
    """Every level must add up to the same block of shares."""
    return (REGISTRAR["CSD nominee"] == sum(CSD.values())
            == sum(sum(book.values()) for book in BROKERS.values()))

if __name__ == "__main__":
    assert totals_agree(), "the chain starts consistent"
    registrar_before = dict(REGISTRAR)

    settle_trade("Broker B", "bob", "Broker A", "alice", 10)

    assert REGISTRAR == registrar_before, \
        "a secondary trade never touches the registrar: the company's list is unchanged"
    assert CSD == {"Broker A": 410, "Broker B": 590}
    assert BROKERS["Broker A"]["alice"] == 160 and BROKERS["Broker B"]["bob"] == 390
    assert totals_agree(), "the levels still add up"

    print(f"registrar   CSD nominee {REGISTRAR['CSD nominee']} (unchanged), "
          f"founder {REGISTRAR['founder']} (unchanged)")
    print(f"depository  {CSD}")
    print(f"brokers     {BROKERS}")
    print("you own an entitlement against your broker, not a line in the "
          "company's own book: two ledgers changed, and neither was the company's")
