"""Lesson 10: the instant scoreboard - four rails, four columns, no winner."""

# Every number here is copied from a printed run of this module's own
# simulations; the comment above each block names its source exercise.
# Real-world adoption figures (FedNow, Pix, UPI and friends) live in the
# lesson prose under <AsOf> dates - code cannot carry an expiry date,
# so perishable numbers stay out of it.

# Source: instant_rail.py (lesson 9), the fixture's last 20 payments.
INSTANT_MEAN_DELAY = 0.0     # minutes: arrival minute == submission minute
BATCH_MEAN_DELAY = 643.7     # minutes: all 20 missed the last cutoff and slept over
INSTANT_PREFUND = 3000       # parked before the day began: six banks x 500
INSTANT_VALUE_MOVED = 795    # what that parked 3000 actually moved
POOL_CEILING = 500           # per bank: a payment the pool cannot cover is refused

# By construction rather than measured: an RTGS engine settles each payment
# at submission (lesson 3, settle_rtgs) and posts its full value in reserves
# (lesson 4, the intraday liquidity replay).
RTGS_DELAY_IN_HOURS = 0      # minutes, while the rail is open
RTGS_RESERVES_PER_100 = 100  # gross settlement: full value, every payment

# Source: four_party.py (lesson 11, previewed here): one tap, printed run.
CARD_AUTH_DELAY = 0          # minutes: the yes/no message at the till
CARD_SETTLE_DELAY = 1440     # minutes: cleared and settled the next day

# Source: fee_split.py (lesson 12, previewed here): the 100.00 purchase.
CARD_MERCHANT_KEEPS = "98.50 of 100.00"

COLUMNS = ("rail", "speed", "cost", "size", "hours")


def build_rows() -> list[tuple[str, str, str, str, str]]:
    """One row per rail; every cell quotes a number from a run already made."""
    return [
        ("RTGS",
         f"{RTGS_DELAY_IN_HOURS} min while open",
         f"{RTGS_RESERVES_PER_100} reserves per 100 - gross",
         "any size, fully covered",
         "business day, then closed"),
        ("batch (DNS)",
         f"{BATCH_MEAN_DELAY:.1f} min mean (late 20)",
         "net positions only",
         "everyday sums, in bulk",
         "two cutoffs; miss and sleep over"),
        ("instant",
         f"{INSTANT_MEAN_DELAY:.1f} min, even at minute 1439",
         f"{INSTANT_PREFUND} parked to move {INSTANT_VALUE_MOVED}",
         f"small, pool-capped ({POOL_CEILING}/bank)",
         "24/7"),
        ("cards",
         f"auth {CARD_AUTH_DELAY} min, money {CARD_SETTLE_DELAY} min",
         f"merchant keeps {CARD_MERCHANT_KEEPS}",
         "purchase sized",
         "tap 24/7, settle on batch days"),
    ]


def render(rows: list[tuple[str, ...]]) -> list[str]:
    """Align the table with plain stdlib string padding - no libraries."""
    table = [COLUMNS] + [tuple(row) for row in rows]
    widths = [max(len(str(row[i])) for row in table) for i in range(len(COLUMNS))]
    lines = ["  ".join(str(cell).ljust(width)
                       for cell, width in zip(row, widths)).rstrip()
             for row in table]
    lines.insert(1, "  ".join("-" * width for width in widths))
    return lines


def main() -> None:
    rows = build_rows()
    assert len(rows) == 4, \
        "four rails share one country: RTGS, batch, instant and cards"
    assert all(len(row) == len(COLUMNS) for row in rows), \
        "every rail answers every column - a blank cell is a dodge"
    assert [row[0] for row in rows] == ["RTGS", "batch (DNS)", "instant", "cards"], \
        "keep the rails in the order the module built them"
    assert INSTANT_MEAN_DELAY == 0.0 and BATCH_MEAN_DELAY > 0, \
        "the instant rail abolishes the wait the batch rail sleeps through"
    assert INSTANT_PREFUND > INSTANT_VALUE_MOVED, \
        "instant speed is bought with liquidity: more was parked than moved"
    assert CARD_AUTH_DELAY == 0 and CARD_SETTLE_DELAY >= 1440, \
        "a card is instant at the till and a batch rail underneath"

    for line in render(rows):
        print(line)
    print("no rail wins every column: speed, cost, size and hours trade against "
          "each other, so a country runs all four at once")


if __name__ == "__main__":
    main()
