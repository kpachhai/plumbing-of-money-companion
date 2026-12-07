"""Verify the course toolkit: right interpreter, right libraries, plotting works."""
import sys

def main() -> None:
    print(f"python {sys.version.split()[0]} at {sys.prefix}")
    if sys.prefix == sys.base_prefix:
        print("WARNING: not inside a virtual environment")
    import numpy
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    print(f"numpy {numpy.__version__}, matplotlib {matplotlib.__version__}")

    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.barh([1], [1.0], color="#2d5d7c")
    ax.barh([2], [0.28], color="#15614e")
    ax.set_yticks([1, 2], ["tier 2: commercial ledgers", "tier 1: central bank"])
    ax.set_xticks([])
    ax.set_title("the two-tier map, drawn by your own toolchain")
    fig.tight_layout()
    fig.savefig("setup_check.png", dpi=150)
    print("wrote setup_check.png - open it; if you can see two bars, everything works")

if __name__ == "__main__":
    main()
