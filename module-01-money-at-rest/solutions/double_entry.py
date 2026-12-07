"""Lesson 3: double entry - every move has two legs, and they must balance."""

ASSET, LIABILITY, EQUITY = "asset", "liability", "equity"

class Stage3Ledger:
    def __init__(self):
        self.accounts = {}   # name -> [kind, balance]

    def open(self, name, kind):
        self.accounts[name] = [kind, 0]

    def post(self, entries, memo=""):
        delta = {ASSET: 0, LIABILITY: 0, EQUITY: 0}
        for name, amount in entries:
            delta[self.accounts[name][0]] += amount
        if delta[ASSET] != delta[LIABILITY] + delta[EQUITY]:
            raise ValueError(f"unbalanced posting: {memo or entries}")
        for name, amount in entries:
            self.accounts[name][1] += amount

if __name__ == "__main__":
    led = Stage3Ledger()
    led.open("reserves", ASSET)
    led.open("alice", LIABILITY)
    led.post([("reserves", 500), ("alice", 500)], "alice deposits 500")
    assert led.accounts["reserves"][1] == 500 and led.accounts["alice"][1] == 500
    try:
        led.post([("alice", -50)], "half a payment")
    except ValueError as e:
        print(f"rejected: {e}")
    else:
        raise AssertionError("an unbalanced posting must raise")
    print("balanced postings enforced; the ledger cannot record half a move")
