"""Lesson 11: where money sleeps - the parking spots, mapped and priced."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INSTRUMENTS = {
    # name: (safety rank 1-5, liquidity rank 1-5)  - stylised, argued in prose
    "T-bills":            (5, 5),
    "repo (secured)":     (4, 4),
    "money market fund":  (4, 3),
    "bank deposit":       (3, 4),
    "commercial paper":   (2, 2),
}

def tbill_price(face: float, annual_yield: float, days: int) -> float:
    """Discount price, formula taken as given; module 4 derives it."""
    # TODO(you): money-market discount convention: face / (1 + yield * days/360).
    # Take it as given here; the present-value lesson in module 4 derives it.
    raise NotImplementedError

if __name__ == "__main__":
    price = tbill_price(100.0, 0.04, 91)
    assert abs(price - 100.0 / (1 + 0.04 * 91 / 360)) < 1e-9
    print(f"91-day bill at 4.00%: price {price:.4f} per 100 face")
    fig, ax = plt.subplots(figsize=(6, 4))
    for name, (safety, liq) in INSTRUMENTS.items():
        ax.scatter(liq, safety)
        ax.annotate(name, (liq, safety), textcoords="offset points", xytext=(6, 4))
    ax.set_xlabel("liquidity (stylised rank)")
    ax.set_ylabel("safety (stylised rank)")
    ax.set_title("where idle cash sleeps")
    fig.tight_layout()
    fig.savefig("sleep_map.png", dpi=150)
    print("wrote sleep_map.png - T-bills sit alone in the top-right corner")
