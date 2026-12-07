"""Lesson 11: isolated, cross and portfolio margin."""

# A hedged book: long the spot, short the perp. Notional in cash terms.
LONG_SPOT, SHORT_PERP = 100_000.0, 95_000.0
RATE = 0.10                      # 10% of notional, the plain requirement

def isolated(long_spot: float, short_perp: float, rate: float = RATE) -> float:
    """Each position margined alone, in its own box."""
    return rate * (long_spot + short_perp)

def cross(long_spot: float, short_perp: float, rate: float = RATE) -> float:
    """One pool of margin behind both, so a gain on one funds a loss on the other."""
    return rate * (long_spot + short_perp)

def portfolio(long_spot: float, short_perp: float, rate: float = RATE,
              correlation: float = 1.0) -> float:
    """Margin the risk of the book rather than the size of the positions."""
    # TODO(you): a long and a short offset each other to the extent they move
    # together. Margin the NET exposure: long_spot - short_perp * correlation,
    # times the rate, and never less than a floor of 5% of the larger leg so
    # that a perfectly hedged book still posts something.
    raise NotImplementedError

def loss_on_move(long_spot: float, short_perp: float, move: float,
                 correlation: float) -> float:
    """The book's profit or loss when spot moves and the hedge only partly follows.

    The long makes `long_spot * move`. The short makes the opposite, but only to
    the extent the perp actually tracks spot, which is what `correlation` says.
    """
    return long_spot * move - short_perp * move * correlation

if __name__ == "__main__":
    iso = isolated(LONG_SPOT, SHORT_PERP)
    crossed = cross(LONG_SPOT, SHORT_PERP)
    port = portfolio(LONG_SPOT, SHORT_PERP, correlation=1.0)
    print(f"same book, three regimes: isolated {iso:,.0f}, cross {crossed:,.0f}, "
          f"portfolio {port:,.0f}")
    saving = 1 - port / iso
    print(f"portfolio margin asks for {saving:.0%} less than isolated")

    assert port < iso, "portfolio margin is the point of portfolio margin"
    assert saving > 0.7, "the saving on a well-hedged book is large: 70% or more"
    assert cross(LONG_SPOT, SHORT_PERP) == iso, \
        "cross margin shares one pool but does not reduce what the book must post"

    # Now the assumption fails: the hedge stops tracking.
    broken = portfolio(LONG_SPOT, SHORT_PERP, correlation=0.5)
    stress = loss_on_move(LONG_SPOT, SHORT_PERP, move=-0.20, correlation=0.5)
    print(f"correlation halves: portfolio requirement rises to {broken:,.0f}")
    print(f"a 20% fall with the hedge only half working loses {stress:,.0f}")

    assert broken > port, "less correlation, more margin: the model does react"
    assert stress < -port, \
        "but the loss on the broken correlation exceeds what was posted for it"
    assert stress > -iso, "isolated margin would have covered it"
    print("portfolio margin prices a relationship between positions, and the "
          "relationship is an assumption; it is worth most when markets are calm "
          "and worth least at exactly the moment it is tested")
