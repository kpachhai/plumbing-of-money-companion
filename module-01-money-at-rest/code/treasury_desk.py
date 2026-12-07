"""Lesson 14: the treasury desk - tomorrow's cash, parked on purpose."""

NEEDS = [  # (day, cash the company must pay that day)
    (1, 400), (3, 250), (7, 300), (30, 500),
]
RATES = {  # stylised overnight-equivalent yields by parking spot
    "overnight repo": 0.040,
    "7-day T-bill": 0.042,
    "30-day T-bill": 0.045,
}

def park(needs, rates) -> dict:
    """Match each need to the LONGEST spot that matures in time."""
    # TODO(you): for each (day, _) in needs pick from rates the spot whose
    # tenor (1, 7 or 30 - parse the leading number, overnight = 1) is the
    # largest that is <= day. Return {day: spot_name}.
    raise NotImplementedError

if __name__ == "__main__":
    plan = park(NEEDS, RATES)
    assert plan == {1: "overnight repo", 3: "overnight repo",
                    7: "7-day T-bill", 30: "30-day T-bill"}
    for day, spot in plan.items():
        print(f"day {day:>2}: {spot}  ({RATES[spot]:.1%})")
    print("never park past the day the cash is needed; yield is the tiebreak")
