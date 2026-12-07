"""Lesson 9: amortisation - how a loan pays itself off, and when."""

PRINCIPAL = 300_000.0
ANNUAL_RATE = 0.05
MONTHS = 360

def monthly_payment(principal: float, annual_rate: float, months: int) -> float:
    """The level payment that retires the loan exactly at the last month."""
    r = annual_rate / 12
    return principal * r / (1 - (1 + r) ** -months)

def schedule(principal: float, annual_rate: float, months: int) -> list:
    """Rows of (month, interest, principal repaid, balance remaining)."""
    r = annual_rate / 12
    payment = monthly_payment(principal, annual_rate, months)
    balance, rows = principal, []
    for month in range(1, months + 1):
        interest = balance * r
        repaid = payment - interest
        balance -= repaid
        rows.append((month, interest, repaid, balance))
    return rows

if __name__ == "__main__":
    rows = schedule(PRINCIPAL, ANNUAL_RATE, MONTHS)
    payment = monthly_payment(PRINCIPAL, ANNUAL_RATE, MONTHS)
    assert len(rows) == MONTHS
    assert abs(rows[-1][3]) < 0.01, "the loan retires exactly at the final payment"
    assert rows[0][1] > rows[0][2], "early on, most of the payment is interest"
    assert rows[-1][2] > rows[-1][1], "by the end, almost all of it is principal"
    crossover = next(m for m, i, p, _ in rows if p > i)
    total_interest = sum(i for _, i, _, _ in rows)
    for m in (1, crossover, MONTHS):
        _, interest, principal_paid, balance = rows[m - 1]
        print(f"month {m:>3}: interest {interest:>8.2f}  principal {principal_paid:>8.2f}  "
              f"balance {balance:>10.2f}")
    print(f"payment {payment:.2f}; interest overtakes principal only at month {crossover} "
          f"of {MONTHS}; total interest paid {total_interest:,.0f} on {PRINCIPAL:,.0f} borrowed")
