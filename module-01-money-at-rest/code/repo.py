"""Lesson 12: repo - cash now against collateral, priced with a haircut."""

def repo_open(cash_lender: dict, cash_borrower: dict, collateral_value: float,
              haircut: float) -> float:
    """Lender wires cash against collateral worth MORE than the cash: the
    haircut is the lender's cushion. Returns the cash amount lent."""
    # TODO(you): lend collateral_value * (1 - haircut): move that cash from
    # lender to borrower, move the collateral the other way (one unit),
    # and return the amount lent. The cushion protects the LENDER.
    raise NotImplementedError

def repo_close(cash_lender: dict, cash_borrower: dict, lent: float,
               overnight_rate: float) -> float:
    interest = lent * overnight_rate / 360
    cash_lender["cash"] += lent + interest
    cash_lender["collateral"] -= 1
    cash_borrower["cash"] -= lent + interest
    cash_borrower["collateral"] += 1
    return interest

if __name__ == "__main__":
    fund = {"cash": 1_000.0, "collateral": 0}
    dealer = {"cash": 0.0, "collateral": 1}
    lent = repo_open(fund, dealer, collateral_value=1_000.0, haircut=0.02)
    assert abs(lent - 980.0) < 1e-9, "a 2% haircut on 1000 lends 980"
    assert fund["collateral"] == 1 and dealer["cash"] == 980.0
    interest = repo_close(fund, dealer, lent, overnight_rate=0.04)
    assert fund["collateral"] == 0 and dealer["collateral"] == 1
    print(f"overnight: lent {lent:.0f} against 1000 of collateral, "
          f"earned {interest:.4f}; the haircut was the lender's seatbelt")
