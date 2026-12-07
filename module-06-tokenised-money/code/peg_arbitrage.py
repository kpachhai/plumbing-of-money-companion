"""Lesson 7: arbitrage and the peg - why the price comes back."""
import random

PAR = 1.0
DEPTH = 2_000_000.0   # how much secondary demand moves the price, stylised
COST = 0.0005         # the round trip is not free: fees, wires, a day of capital
CAPACITY = 25_000.0   # how much one redeemer can push through per round

def market_price(net_demand: float) -> float:
    """A crude secondary market: excess demand pushes the price off par."""
    return PAR + net_demand / DEPTH

def arbitrage(price: float, cost: float = COST) -> str:
    """What an authorised redeemer does at this price."""
    # TODO(you): return "mint", "redeem" or "wait".
    # Above par plus the cost, minting at par and selling into the market
    # profits, which adds supply and pushes the price down. Below par minus
    # the cost, buying cheap and redeeming at par profits, which removes
    # supply and pushes the price up. Inside that band, nothing is worth doing.
    raise NotImplementedError

if __name__ == "__main__":
    rng = random.Random(41)
    net_demand, path = 60_000.0, []
    for _ in range(40):
        price = market_price(net_demand)
        path.append(price)
        action = arbitrage(price)
        if action == "mint":            # mint at par, sell above: supply rises
            net_demand -= min(CAPACITY, (price - (PAR + COST)) * DEPTH)
        elif action == "redeem":        # buy below par, redeem at par
            net_demand += min(CAPACITY, ((PAR - COST) - price) * DEPTH)
        net_demand += rng.uniform(-5_000, 5_000)
    assert path[0] > 1.02, f"the shock must start the price clearly above par: {path[0]}"
    assert max(abs(p - PAR) for p in path[5:]) < 0.005, \
        "once the gap is closed the price stays inside a narrow band"
    assert abs(path[-1] - PAR) < abs(path[0] - PAR) / 4, \
        "arbitrage must pull the price back toward par"
    assert arbitrage(1.02) == "mint" and arbitrage(0.98) == "redeem"
    assert arbitrage(1.0) == "wait", "inside the band there is nothing to arbitrage"
    print(f"price {path[0]:.4f} -> {path[-1]:.4f} over 40 rounds of arbitrage, "
          f"settling inside {max(abs(p - PAR) for p in path[5:]):.2%} of par")
    print("the peg is not enforced by anybody: it holds because minting at par and "
          "selling above it is free money, and free money gets taken")
