"""Lesson 16: the treasury desk as software, inside a cage."""

ALLOWLIST = {"tbill-fund", "payroll-account", "operating-account"}
PER_HOUR_LIMIT = 500_000.0

class Cage:
    """The rules that stand between an agent and the payment rails."""

    def __init__(self, limit: float = PER_HOUR_LIMIT):
        self.limit, self.spent_this_hour, self.stopped = limit, 0.0, False

    def kill(self) -> None:
        self.stopped = True

    def authorise(self, destination: str, amount: float) -> bool:
        """Every payment the agent wants to make passes through here."""
        if self.stopped:
            return False
        if destination not in ALLOWLIST:
            return False
        if self.spent_this_hour + amount > self.limit:
            return False
        self.spent_this_hour += amount
        return True

def sweep_rule(hour: int, idle_cash: float, payroll_due_in: int) -> tuple:
    """The desk's overnight decision, written as a rule instead of a habit."""
    if payroll_due_in <= 1 and idle_cash < 2_000_000:
        return ("operating-account", min(idle_cash, 400_000.0))
    if hour >= 18 and idle_cash > 1_000_000:
        return ("tbill-fund", 400_000.0)
    return (None, 0.0)

if __name__ == "__main__":
    cage = Cage()
    assert cage.authorise("tbill-fund", 400_000), "an allowed payment goes through"
    assert not cage.authorise("tbill-fund", 400_000), \
        "the second one breaches the hourly cap"
    assert not cage.authorise("unknown-wallet", 1.0), "and strangers never pass"

    destination, amount = sweep_rule(hour=19, idle_cash=3_000_000, payroll_due_in=5)
    assert destination == "tbill-fund" and amount == 400_000
    destination, amount = sweep_rule(hour=19, idle_cash=1_500_000, payroll_due_in=1)
    assert destination == "operating-account", "payroll comes before yield, always"

    runaway = Cage()
    allowed = sum(1 for _ in range(50) if runaway.authorise("tbill-fund", 100_000))
    assert allowed == 5, f"the cap stopped a runaway loop after {allowed} payments"

    stopped = Cage()
    stopped.kill()
    assert not stopped.authorise("tbill-fund", 1.0), "the kill switch outranks everything"
    print(f"a runaway loop of 50 payments was stopped after {allowed}, "
          f"having moved {allowed * 100_000:,} of a {PER_HOUR_LIMIT:,.0f} cap")
    print("the agent is not trusted and does not need to be: it proposes, and a cage "
          "written in code decides, which is the only arrangement that survives the "
          "agent being wrong at three in the morning")
