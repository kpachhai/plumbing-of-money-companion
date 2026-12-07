"""Lesson 4: intraday liquidity - the reserves you post buy the delay you avoid."""

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))

from rails_workbench import load_fixture
from rtgs_rail import RtgsRail, build_world

LEVELS = (500, 1000, 2000, 4000, 8000)


def run_day(payments: list[dict], reserves_per_bank: int) -> tuple[int, int, int]:
    """Replay the payments through a fresh rail; return what this level cost.

    Returns (delayed, unsettled, peak): how many payments could not settle on
    arrival, how many were still queued at the close, and the deepest the
    queue ever got.
    """
    rail = RtgsRail(build_world(reserves_per_bank))
    delayed = sum(0 if rail.offer(p) else 1 for p in payments)
    rail.world.assert_world()
    return delayed, len(rail.fifo), rail.peak_queue


def sweep(payments: list[dict], levels: tuple[int, ...]) -> list[tuple]:
    """One row per reserve level: (posted, delayed, unsettled, peak)."""
    # TODO(you): the sweep loop. For each level in `levels`, call
    # run_day(payments, level) - it builds a FRESH world each time, so the
    # runs cannot contaminate each other - and collect one row
    # (level, delayed, unsettled, peak). Return the rows in `levels` order.
    raise NotImplementedError


if __name__ == "__main__":
    payments = load_fixture()["payments"][:50]
    rows = sweep(payments, LEVELS)
    print("reserves posted | delayed (of 50) | unsettled at close | peak queue")
    for level, delayed, unsettled, peak in rows:
        print(f"{level:15d} | {delayed:15d} | {unsettled:18d} | {peak:10d}")
    assert len(rows) == len(LEVELS), "one row per reserve level swept"
    for (_, more_waiting, *_), (_, less_waiting, *_) in zip(rows, rows[1:]):
        assert more_waiting >= less_waiting, \
            "posting more reserves never delays more payments"
    assert rows[0][1] > rows[-1][1], \
        "the trade-off is real: cheap liquidity is paid for in waiting"
    assert rows[-1][2] == 0, \
        "post enough reserves and the queue never survives to the close"
    print("intraday liquidity is the price of immediacy: post fewer reserves "
          "and payments wait - timing and ordering, not daily totals, set the bill")
