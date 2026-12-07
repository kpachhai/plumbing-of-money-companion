"""Lesson 16 milestone: the border crossing, assembled.

The module's pieces, compact: the correspondent corridor with fees,
screening and cutoffs; the Herstatt break without and then with PvP; the
netting engine's three-mode report; and the remittance cost stack at two
sizes. If your own lesson 6, 11 and 13-15 wrappers live importable on
sys.path, swap these for them; the measurements must not change.

Two Worlds, one per currency zone - money never crosses the border, only
claims on it do: the deposit Sakura keeps at Liberty IS Sakura's dollars.
"""
import random
import time
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, LedgerError

# -- the corridor: New York to Tokyo ----------------------------------------
INTENT_COUNT = 40
ALICE_OPENING = 100_000          # USD; covers the whole fixture
YEN_FLOAT = 10_000_000           # Sakura's pre-funded payout float
ORIGIN_FEE = 15                  # USD, fixed, charged by Hudson
LIFT_FEE = 10                    # USD, per correspondent hop (two of them)
LIFT_FEE_JPY = 1_500             # Sakura's lifting fee: 10 USD at mid
MID_MILLI = 150_000              # mid-market rate, milli-yen per USD
BID_MILLI = 149_625              # what the customer gets: mid less 25 bps
SPREAD_BPS = 50                  # full spread; one conversion pays half

DAY = 1440                       # the clock runs in New York minutes
FED_OPEN, FED_CLOSE = 480, 1080  # Fedwire window, 08:00-18:00 NY
BOJ_OPEN, BOJ_CLOSE = 1140, 180  # BOJ-NET, Tokyo 09:00-17:00 = 19:00-03:00 NY
HOP_MINUTES = 30                 # each interbank settlement hop
BOOK_MINUTES = 60                # correspondent book transfer plus messaging
SCREEN_HOLD = 2880               # a sanctions review parks a payment two days

# -- the Herstatt trade ------------------------------------------------------
PRINCIPAL_USD = 1_000_000
PRINCIPAL_JPY = 150_000_000      # the agreed yen leg, struck at mid


def make_intents() -> list:
    """The module fixture: 40 seeded payment intents down one corridor.
    Per intent, in draw order: arrival minute, amount, screening flag.
    Sorted by arrival; ties keep draw order."""
    rng = random.Random(11)
    intents = []
    for _ in range(INTENT_COUNT):
        minute = rng.randint(0, DAY - 1)
        amount = 10 * rng.randint(5, 200)
        flagged = rng.random() < 0.10
        intents.append({"minute": minute, "amount": amount, "flagged": flagged})
    intents.sort(key=lambda intent: intent["minute"])
    return intents


def build_corridor() -> tuple:
    """Two Worlds joined only by deposits: the canonical corridor.

    USD zone: Hudson (origin) and Liberty (US correspondent). JPY zone:
    Sakura (JP correspondent) and Fuji (destination). Sakura's dollars
    are a deposit at Liberty - its nostro; Liberty's yen are a deposit at
    Sakura. No account bridges the two Worlds, ever."""
    usd, jpy = World(), World()
    hudson = usd.admit(Bank("Hudson"))
    liberty = usd.admit(Bank("Liberty"))
    sakura = jpy.admit(Bank("Sakura"))
    fuji = jpy.admit(Bank("Fuji"))
    hudson.open_deposit("alice-nyc")
    liberty.open_deposit("sakura-usd-nostro")
    sakura.open_deposit("sakura-fx-desk")
    fuji.open_deposit("kenji-tokyo")
    usd.endow("Hudson", "alice-nyc", ALICE_OPENING)
    jpy.endow("Sakura", "sakura-fx-desk", YEN_FLOAT)
    return usd, jpy


def wait_until_open(t: int, opens: int, closes: int) -> int:
    """Roll the clock forward to the next minute the window is open.
    Windows are minutes-of-day and may wrap midnight, like BOJ-NET's
    Tokyo day does when told in New York time."""
    while True:
        m = t % DAY
        inside = (opens <= m < closes) if opens <= closes \
            else (m >= opens or m < closes)
        if inside:
            return t
        t += 1


def send_intent(usd: World, jpy: World, intent: dict) -> dict:
    """One remittance down the corridor: three hops, two fees en route,
    one screening gate, one conversion, every hop a balanced posting.

    The ledgers record value; the clock records when it becomes real for
    Kenji. Fees first, then hop 1 on Fedwire (origin to correspondent),
    the book transfer that credits Sakura's nostro, Liberty's screening
    gate, the FX conversion, and hop 3 on BOJ-NET out of Sakura's
    pre-funded yen float."""
    amount = intent["amount"]
    t = intent["minute"]

    # Hudson's fixed fee, then hop 1: Fedwire moves amount-15 to Liberty,
    # landing in Sakura's nostro - hop 2 is that book credit at Liberty.
    usd.banks["Hudson"].post(
        [("alice-nyc", -ORIGIN_FEE), ("equity", ORIGIN_FEE)],
        memo="origin fixed fee")
    usd.submit(amount - ORIGIN_FEE, "Hudson", "alice-nyc",
               "Liberty", "sakura-usd-nostro")
    t = wait_until_open(t, FED_OPEN, FED_CLOSE)
    usd.settle()
    t += HOP_MINUTES

    # Liberty lifts its fee off the vostro it hosts, screens the payment,
    # and messages Sakura. A name match parks the payment for two days -
    # the compliance hold dwarfs every other delay in the chain.
    usd.banks["Liberty"].post(
        [("sakura-usd-nostro", -LIFT_FEE), ("equity", LIFT_FEE)],
        memo="correspondent lifting fee")
    t += BOOK_MINUTES
    if intent["flagged"]:
        t += SCREEN_HOLD

    # Sakura converts what remains at the bid - the customer's side of
    # the spread - and keeps its own lifting fee in yen: the payout is
    # that much lighter, and the difference stays on Sakura's desk. The
    # dollars themselves never move again: they pile up in the nostro.
    converted_usd = amount - ORIGIN_FEE - LIFT_FEE
    yen_paid = converted_usd * BID_MILLI // 1000 - LIFT_FEE_JPY

    # Hop 3: BOJ-NET pays Kenji from the pre-funded float, Tokyo hours.
    jpy.submit(yen_paid, "Sakura", "sakura-fx-desk", "Fuji", "kenji-tokyo")
    t = wait_until_open(t, BOJ_OPEN, BOJ_CLOSE)
    jpy.settle()
    t += HOP_MINUTES

    return {"amount": amount, "yen_paid": yen_paid,
            "elapsed": t - intent["minute"], "flagged": intent["flagged"]}


def check_corridor(usd: World, jpy: World, records: list) -> None:
    """The conservation checks: both Worlds' invariants hold and every
    dollar and yen is exactly where the fee schedule says it must be."""
    usd.assert_world()
    jpy.assert_world()
    total_sent = sum(record["amount"] for record in records)
    total_yen = sum(record["yen_paid"] for record in records)
    n = len(records)
    assert usd.banks["Hudson"].balance("alice-nyc") \
        == ALICE_OPENING - total_sent, \
        "Alice pays the face amount and not a cent more: every fee " \
        "downstream comes out of what travels, not out of her account twice"
    assert usd.banks["Hudson"].balance("equity") == n * ORIGIN_FEE, \
        "the origin bank's take is the fixed fee, once per intent"
    assert usd.banks["Liberty"].balance("equity") == n * LIFT_FEE, \
        "the correspondent's take is one lifting fee per intent"
    assert usd.banks["Liberty"].balance("sakura-usd-nostro") \
        == total_sent - n * (ORIGIN_FEE + LIFT_FEE), \
        "the dollars never left the country: everything not taken in " \
        "USD fees is sitting in Sakura's nostro at Liberty"
    assert jpy.banks["Fuji"].balance("kenji-tokyo") == total_yen, \
        "Kenji receives exactly the converted, fee-lightened yen"
    assert jpy.banks["Sakura"].balance("sakura-fx-desk") \
        == YEN_FLOAT - total_yen, \
        "every yen Kenji got came out of the pre-funded float - the " \
        "float is the corridor's parked, idle cost"
    flagged = [record for record in records if record["flagged"]]
    clean = [record for record in records if not record["flagged"]]
    assert flagged and clean, \
        "the fixture must exercise both the screened and the clean path"
    assert min(r["elapsed"] for r in flagged) >= SCREEN_HOLD, \
        "a compliance hold is measured in days, not minutes"
    assert max(r["elapsed"] for r in clean) < SCREEN_HOLD, \
        "no clean payment waits as long as a screened one"
    assert min(r["elapsed"] for r in records) >= 2 * HOP_MINUTES, \
        "even the luckiest payment pays every hop's clock"


# -- Herstatt, then PvP ------------------------------------------------------
def fx_trade_worlds() -> tuple:
    """A fresh pair of Worlds for one interbank FX trade: Liberty sells
    dollars for Sakura's yen. Each side's foreign money is, as always, a
    deposit at the other's bank - the nostro pattern again."""
    usd, jpy = World(), World()
    liberty = usd.admit(Bank("Liberty"))
    liberty.open_deposit("liberty-fx-desk")
    liberty.open_deposit("sakura-usd-nostro")
    usd.endow("Liberty", "liberty-fx-desk", PRINCIPAL_USD)
    sakura = jpy.admit(Bank("Sakura"))
    sakura.open_deposit("sakura-fx-desk")
    sakura.open_deposit("liberty-jpy-nostro")
    jpy.endow("Sakura", "sakura-fx-desk", PRINCIPAL_JPY)
    return usd, jpy


def herstatt_loss_without_pvp() -> int:
    """Pay first, hope second. Tokyo's evening is New York's morning:
    the dollar leg settles, then Sakura fails before the yen leg posts.
    Returns Liberty's loss in USD - the full principal, 1974's lesson."""
    usd, jpy = fx_trade_worlds()
    usd.submit(PRINCIPAL_USD, "Liberty", "liberty-fx-desk",
               "Liberty", "sakura-usd-nostro")
    usd.settle()
    # Between the legs, the regulator closes Sakura: its yen desk is
    # written down to nothing - depositors become creditors in wind-up.
    jpy.banks["Sakura"].post(
        [("sakura-fx-desk", -PRINCIPAL_JPY), ("equity", PRINCIPAL_JPY)],
        memo="Sakura fails between the legs")
    refused = False
    try:
        jpy.submit(PRINCIPAL_JPY, "Sakura", "sakura-fx-desk",
                   "Sakura", "liberty-jpy-nostro")
    except LedgerError:
        refused = True
    assert refused, "a failed bank cannot fund its leg: the ledger refuses"
    yen_received = jpy.banks["Sakura"].balance("liberty-jpy-nostro")
    usd_paid = PRINCIPAL_USD - usd.banks["Liberty"].balance("liberty-fx-desk")
    return usd_paid - yen_received * 1000 // MID_MILLI


def pvp_settle(usd_world: World, jpy_world: World,
               usd_leg: tuple, jpy_leg: tuple) -> bool:
    """Payment versus payment: both legs or neither, wrapped around two
    Worlds. Validate that BOTH payers can fund before EITHER leg posts;
    a leg that cannot fund refuses the whole trade and nothing moves.
    Legs are (amount, payer_bank, payer, payee_bank, payee), the same
    shape World.submit takes."""
    usd_amount, usd_payer_bank, usd_payer = usd_leg[0], usd_leg[1], usd_leg[2]
    jpy_amount, jpy_payer_bank, jpy_payer = jpy_leg[0], jpy_leg[1], jpy_leg[2]
    if usd_world.banks[usd_payer_bank].balance(usd_payer) < usd_amount:
        return False
    if jpy_world.banks[jpy_payer_bank].balance(jpy_payer) < jpy_amount:
        return False
    usd_world.submit(*usd_leg)
    usd_world.settle()
    jpy_world.submit(*jpy_leg)
    jpy_world.settle()
    return True


def herstatt_loss_with_pvp() -> int:
    """The identical trade, the identical failure, one atomic settlement.
    Sakura is already gone when the PvP window opens, so the primitive
    refuses both legs: Liberty keeps its principal. The dangerous window
    is not survived - it is removed. Returns Liberty's loss: zero."""
    usd, jpy = fx_trade_worlds()
    jpy.banks["Sakura"].post(
        [("sakura-fx-desk", -PRINCIPAL_JPY), ("equity", PRINCIPAL_JPY)],
        memo="Sakura fails before the settlement window")
    settled = pvp_settle(
        usd, jpy,
        (PRINCIPAL_USD, "Liberty", "liberty-fx-desk",
         "Liberty", "sakura-usd-nostro"),
        (PRINCIPAL_JPY, "Sakura", "sakura-fx-desk",
         "Sakura", "liberty-jpy-nostro"))
    assert settled is False, \
        "PvP refuses a trade its counterparty cannot fund: both or neither"
    return PRINCIPAL_USD - usd.banks["Liberty"].balance("liberty-fx-desk")


# -- the netting engine's report --------------------------------------------
NETTING_BANKS = ("Alder", "Birch", "Cedar", "Damson")


def obligation_tape() -> list:
    """Lessons 13-15's tape, byte for byte: 20 seeded USD obligations
    among four dealer banks, one day of FX-trade dollar legs."""
    rng = random.Random(11)
    tape = []
    for _ in range(20):
        payer, payee = rng.sample(NETTING_BANKS, 2)
        amount = 10 * rng.randrange(1, 51)
        tape.append((payer, payee, amount))
    return tape


def netting_report(tape: list) -> list:
    """Gross, bilateral, multilateral: payment count and cash moved for
    the same tape under each mode - the module's engines in three rows."""
    owed = {}
    for payer, payee, amount in tape:
        first, second = sorted((payer, payee))
        sign = 1 if payer == first else -1
        owed[(first, second)] = owed.get((first, second), 0) + sign * amount
    bilateral = [amount for amount in map(abs, owed.values()) if amount]
    nets = {name: 0 for name in NETTING_BANKS}
    for payer, payee, amount in tape:
        nets[payer] -= amount
        nets[payee] += amount
    assert sum(nets.values()) == 0, \
        "nets must sum to zero: one bank's receipt is another's payment"
    return [
        ("gross", len(tape), sum(amount for _, _, amount in tape)),
        ("bilateral net", len(bilateral), sum(bilateral)),
        ("multilateral net", sum(1 for net in nets.values() if net != 0),
         sum(net for net in nets.values() if net > 0)),
    ]


# -- the remittance cost stack ----------------------------------------------
def cost_stack(amount: int) -> dict:
    """What the corridor really charges, decomposed: the fixed origin
    fee, the two lifting fees, and the customer's half of the spread on
    the converted amount - then the total as a percentage of the send."""
    fixed = ORIGIN_FEE
    per_hop = 2 * LIFT_FEE
    spread = (amount - ORIGIN_FEE - LIFT_FEE) * (SPREAD_BPS / 2) / 10_000
    total = fixed + per_hop + spread
    return {"fixed": fixed, "per_hop": per_hop, "spread": spread,
            "total": total, "pct": 100 * total / amount}


# -- the end-to-end driver ---------------------------------------------------
def run_project() -> None:
    """The whole border crossing, in order, every assertion live."""
    started = time.perf_counter()

    # 1. The corridor: 40 intents, three hops, fees, screening, cutoffs.
    usd, jpy = build_corridor()
    records = [send_intent(usd, jpy, intent) for intent in make_intents()]
    check_corridor(usd, jpy, records)
    hours = sorted(record["elapsed"] / 60 for record in records)
    screened = sum(1 for record in records if record["flagged"])
    print(f"corridor: {len(records)} intents crossed, {screened} screened")
    print(f"  fastest {hours[0]:5.1f} h   slowest {hours[-1]:6.1f} h   "
          f"median {hours[len(hours) // 2]:5.1f} h")

    # 2. Herstatt without PvP, then with it.
    loss_naked = herstatt_loss_without_pvp()
    assert loss_naked == PRINCIPAL_USD, \
        "pay first and your loss is the whole principal, not the margin"
    loss_pvp = herstatt_loss_with_pvp()
    assert loss_pvp == 0, \
        "both legs or neither: PvP takes the principal off the table"
    print(f"herstatt: loss without pvp {loss_naked}   "
          f"loss with pvp {loss_pvp}")

    # 3. The netting engine's report.
    rows = netting_report(obligation_tape())
    print(f"{'mode':17s} {'payments':>8s} {'cash moved':>11s}")
    for name, payments, cash in rows:
        print(f"{name:17s} {payments:8d} {cash:11d}")
    assert rows[0][2] > rows[1][2] > rows[2][2], \
        "each netting step cancels more offsetting flow: cash moved falls"
    assert rows[0][1] > rows[1][1] > rows[2][1], \
        "each netting step carries the same day in fewer payments"

    # 4. The cost stack at two sizes: the fixed parts do not shrink.
    small, large = cost_stack(200), cost_stack(10_000)
    print(f"{'stack':9s} {'fixed':>6s} {'per-hop':>8s} {'spread':>7s} "
          f"{'total':>7s} {'pct':>7s}")
    for label, stack in (("200", small), ("10,000", large)):
        print(f"{label:9s} {stack['fixed']:6d} {stack['per_hop']:8d} "
              f"{stack['spread']:7.2f} {stack['total']:7.2f} "
              f"{stack['pct']:6.2f}%")
    assert small["pct"] > 10 * large["pct"], \
        "the fixed fees do not shrink with the payment: the small " \
        "remittance pays over ten times the rate the large one does"

    elapsed = time.perf_counter() - started
    assert elapsed < 60, "the whole milestone runs in under a minute"
    print(f"wall clock {elapsed:.2f}s (budget 60s)")
    print("the border crossed, the loss removed, the difference settled")


if __name__ == "__main__":
    run_project()
