"""Lesson 12: interchange - who gets paid what from a single 100.00 tap."""

# All amounts are in cents: fee arithmetic must land exactly, and floats drift.
PURCHASE = 100_00         # the cardholder taps for 100.00
INTERCHANGE = 1_00        # stylised 1.0: the acquirer pays the issuer
SCHEME_FEE = 10           # 0.10: issuer and acquirer each pay the network
ACQUIRER_MARGIN = 40      # 0.40: what the acquirer keeps for itself


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def split(purchase: int) -> dict[str, int]:
    """What each party ends the day with, in cents, from one tap of `purchase`."""
    # TODO(you): the split arithmetic. From one tap of `purchase`:
    # - the merchant receives the purchase minus everything the other three keep;
    # - interchange flows acquirer -> issuer, so it is the issuer's revenue,
    #   and the issuer still owes the network its own scheme fee;
    # - the network collects SCHEME_FEE from the issuer AND from the acquirer;
    # - the acquirer keeps ACQUIRER_MARGIN after passing interchange on.
    # Return {"merchant": ..., "issuer": ..., "network": ..., "acquirer": ...}
    # where the last three are each party's NET earnings from the tap.
    raise NotImplementedError


def main() -> None:
    takings = split(PURCHASE)
    fees = takings["issuer"] + takings["network"] + takings["acquirer"]

    assert takings["merchant"] + fees == PURCHASE, \
        "conservation: every cent of the tap lands somewhere - fees reallocate, they never leak"
    assert takings["merchant"] < PURCHASE, \
        "accepting cards is never free: the merchant funds the system"
    assert takings["issuer"] < INTERCHANGE, \
        "interchange is the issuer's revenue, not its profit: the issuer pays the network too"
    assert takings["network"] == 2 * SCHEME_FEE, \
        "the network charges both sides of every tap"

    print(f"the cardholder taps for {money(PURCHASE)} and pays exactly "
          f"{money(PURCHASE)} - every fee hides merchant-side")
    print(f"the merchant receives {money(takings['merchant'])}; "
          f"the {money(fees)} gap is the merchant discount:")
    print(f"  interchange      {money(INTERCHANGE)}  acquirer -> issuer, "
          f"funding rewards and fraud losses")
    print(f"  scheme fees      {money(2 * SCHEME_FEE)}  {money(SCHEME_FEE)} "
          f"from each side to the network")
    print(f"  acquirer margin  {money(ACQUIRER_MARGIN)}  kept for terminals, risk and float")
    print(f"net take-home: issuer {money(takings['issuer'])}, "
          f"network {money(takings['network'])}, acquirer {money(takings['acquirer'])}")
    print(f"the merchant keeps {money(takings['merchant'])} of {money(PURCHASE)}: "
          f"interchange makes the merchant's side fund the cardholder's bank, "
          f"and that flow is the lever regulators cap")


if __name__ == "__main__":
    main()
