"""Lesson 9: the remittance cost stack - fixed tolls punish small payments.

Two stylised providers price the same corridor. Their numbers are teaching
numbers, chosen to make the shape of the stack visible; the real corridor
averages live in the lesson prose under an <AsOf> date, never in code.
"""

BANK_STACK = {
    "name": "bank",
    "flat": 15.0,            # one wire fee, charged whatever the size
    "hop_fees": [5.0, 5.0],  # two correspondent hops, each takes its cut
    "fx_margin_bps": 250,    # the spread hidden inside the exchange rate
}

DIGITAL_STACK = {
    "name": "digital",
    "flat": 2.0,             # one thin platform fee
    "hop_fees": [],          # no correspondents: the provider pre-funds both ends
    "fx_margin_bps": 90,
}

AMOUNTS = (200, 10_000)


def stack_cost(stack: dict, amount: int) -> float:
    """The provider-stack evaluator: what one remittance pays, in dollars."""
    # TODO(you): the provider-stack evaluator.
    # A provider's stack is three tolls charged together on one payment:
    #   flat       stack["flat"] - charged once, blind to the amount
    #   hop fees   sum(stack["hop_fees"]) - one per correspondent hop,
    #              equally blind to the amount
    #   FX margin  stack["fx_margin_bps"] basis points of the amount:
    #              amount * bps / 10_000 (lesson 8: one basis point is a
    #              hundredth of one percent)
    # Return the three added together, in dollars.
    raise NotImplementedError


if __name__ == "__main__":
    rows = []
    for stack in (BANK_STACK, DIGITAL_STACK):
        for amount in AMOUNTS:
            cost = stack_cost(stack, amount)
            rows.append((stack["name"], amount, cost, 100.0 * cost / amount))

    bank_small, bank_large, digital_small, digital_large = rows
    assert abs(bank_small[2] - 30.0) < 1e-9, \
        "the bank stack on 200: 15 flat + 5 + 5 in hops + 5.00 of FX margin"
    assert abs(bank_large[2] - 275.0) < 1e-9, \
        "the bank stack on 10,000: the flat parts unchanged, only the margin grew"
    assert abs(digital_small[2] - 3.8) < 1e-9, \
        "the digital stack on 200: 2 flat + 1.80 of FX margin, no hops to feed"
    assert abs(digital_large[2] - 92.0) < 1e-9, \
        "the digital stack on 10,000: 2 flat + 90.00 of FX margin"
    for small, large in ((bank_small, bank_large), (digital_small, digital_large)):
        assert small[3] > large[3], (
            "the flat parts of a stack do not shrink with the payment, so the "
            "small remittance always pays more in percentage terms")
    assert bank_small[3] > 5 * bank_large[3], (
        "same provider, same corridor: the 200 dollar payment pays over five "
        "times the percentage, because 25 of its 30 dollars of cost are blind "
        "to the amount")
    assert digital_small[2] < bank_small[2] and digital_large[2] < bank_large[2], (
        "fewer hops and a thinner margin beat the bank stack at both sizes - "
        "the saving is structural, not a discount")

    print(f"{'provider':<10}{'amount':>8}{'cost':>10}{'cost %':>9}")
    for name, amount, cost, pct in rows:
        print(f"{name:<10}{amount:>8}{cost:>10.2f}{pct:>8.2f}%")
    print("the fixed parts of the stack do not shrink with the payment: "
          "the same bank stack costs 15.00% at 200 and 2.75% at 10,000 - "
          "small remittances pay brutally more")
