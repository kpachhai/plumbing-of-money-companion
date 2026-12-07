"""One clearing day for five banks, gross versus net. Stdlib only."""

BANKS = ["Alder", "Birch", "Cedar", "Damson", "Elm"]
# OWES[i][j] = what BANKS[i] owes BANKS[j] from today's cheques.
OWES = [
    [0, 120, 40, 0, 75],
    [90, 0, 65, 30, 0],
    [10, 55, 0, 80, 20],
    [60, 0, 25, 0, 45],
    [35, 70, 0, 15, 0],
]

def gross_total() -> int:
    return sum(sum(row) for row in OWES)

def net_positions() -> dict:
    # TODO(you): for each bank, net = what others owe it MINUS what it owes
    # others. Return {bank_name: net}. The nets must sum to zero.
    raise NotImplementedError

if __name__ == "__main__":
    gross = gross_total()
    nets = net_positions()
    assert sum(nets.values()) == 0, "net positions must sum to zero"
    cash_moved = sum(v for v in nets.values() if v > 0)
    for bank in BANKS:
        print(f"{bank:8s} net {nets[bank]:+d}")
    print(f"gross obligations {gross}; cash that actually moves {cash_moved}; shrinkage {gross / cash_moved:.1f}x")
