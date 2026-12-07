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
    def tenor(spot):
        head = spot.split("-")[0].split()[0]
        return 1 if head == "overnight" else int(head)
    plan = {}
    for day, _ in needs:
        fits = [s for s in rates if tenor(s) <= day]
        plan[day] = max(fits, key=tenor)
    return plan

if __name__ == "__main__":
    plan = park(NEEDS, RATES)
    assert plan == {1: "overnight repo", 3: "overnight repo",
                    7: "7-day T-bill", 30: "30-day T-bill"}
    for day, spot in plan.items():
        print(f"day {day:>2}: {spot}  ({RATES[spot]:.1%})")
    print("never park past the day the cash is needed; yield is the tiebreak")
