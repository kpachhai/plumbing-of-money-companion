"""Lesson 14: what actually gets tokenised, and the gap at Monday's open."""
import random

def weekend_drift(seed: int = 47, hours: int = 60) -> dict:
    """The token trades all weekend; the underlying market is shut."""
    rng = random.Random(seed)
    friday_close = 100.0
    token_price, path = friday_close, [friday_close]
    for _ in range(hours):
        token_price *= (1 + rng.uniform(-0.004, 0.0035))
        path.append(token_price)
    return {"underlying": friday_close, "token_close": token_price,
            "gap": token_price - friday_close,
            "gap_pct": (token_price - friday_close) / friday_close}

if __name__ == "__main__":
    result = weekend_drift()
    assert result["underlying"] == 100.0, "the underlying market never opened"
    assert result["token_close"] != 100.0, "the token traded all weekend"
    assert abs(result["gap"]) > 0.5, "a weekend of drift opens a real gap"
    print(f"Friday close {result['underlying']:.2f}; token traded to "
          f"{result['token_close']:.2f} over the weekend")
    print(f"gap at Monday's open: {result['gap']:+.2f} ({result['gap_pct']:+.2%})")
    print("round-the-clock trading of a token whose underlying keeps banking hours does "
          "not make the asset liquid; it makes the token a forecast of Monday")
