"""Lesson 15: ISO 20022 - a schema parses; free text guesses."""
import random
import re
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank

PAYERS = ("HOLT", "OKAFOR", "SINGH", "NDIAYE")
PAYEES = ("DOYLE", "PRICE", "KOWALSKI", "ABE")
N_MESSAGES = 20


def make_messages():
    """Twenty payments, each rendered twice: as structured ISO-style
    fields, and as the free-text blob a telex operator might have typed.
    Six recurring free-text house styles, cycled deterministically."""
    rng = random.Random(7)
    rows = []
    for index in range(N_MESSAGES):
        payer = rng.choice(PAYERS)
        payee = rng.choice(PAYEES)
        template = index % 6
        if template == 5:
            amount = rng.randrange(10, 96) * 100   # forces a thousands comma
        else:
            amount = rng.randrange(10, 96) * 10
        reference = rng.randrange(1000, 9999)
        truth = (payer, payee, amount)
        iso = {"debtor": payer, "creditor": payee, "amount": amount,
               "currency": "GBP", "reference": str(reference)}
        blob = [
            f"PAY {amount} FROM {payer} TO {payee}",
            f"PAYMENT OF {amount} FROM {payer} TO {payee} REF {reference}",
            f"REF {reference} TRANSFER {amount} FROM {payer} TO {payee}",
            f"{payer} PAYS {payee} {amount}",
            f"B/O {payer} BNF {payee} AMOUNT {amount}",
            f"PAY {amount:,} FROM {payer} TO {payee}",
        ][template]
        rows.append((truth, iso, blob))
    return rows


def parse_structured(message: dict):
    """Well-defined keys: every field has one place and one meaning."""
    return (message["debtor"], message["creditor"], int(message["amount"]))


def parse_free_text(blob: str):
    """Deliberately best-effort, like fifty years of real MT parsers:
    grab the FIRST run of digits as the amount and hunt for the FROM and
    TO keywords. Returns (payer, payee, amount), or None when a hunt
    misses. The naivety is the lesson: a reference number arriving before
    the amount, or a thousands comma splitting the digits, parses WRONG
    rather than failing."""
    amount_match = re.search(r"\d+", blob)
    payer_match = re.search(r"FROM (\w+)", blob)
    payee_match = re.search(r"TO (\w+)", blob)
    if not (amount_match and payer_match and payee_match):
        return None
    return (payer_match.group(1), payee_match.group(1), int(amount_match.group()))


def demo() -> None:
    rows = make_messages()
    iso_fail = iso_false = 0
    free_fail = free_false = 0
    for truth, iso, blob in rows:
        try:
            parsed = parse_structured(iso)
        except KeyError:
            iso_fail += 1
        else:
            if parsed != truth:
                iso_false += 1
        parsed = parse_free_text(blob)
        if parsed is None:
            free_fail += 1
        elif parsed != truth:
            free_false += 1

    iso_ok = N_MESSAGES - iso_fail - iso_false
    free_ok = N_MESSAGES - free_fail - free_false
    print(f"{'source':16s} {'correct':>8s} {'failures':>9s} {'false matches':>14s}")
    print(f"{'structured ISO':16s} {iso_ok:8d} {iso_fail:9d} {iso_false:14d}")
    print(f"{'free text':16s} {free_ok:8d} {free_fail:9d} {free_false:14d}")

    assert iso_fail == 0 and iso_false == 0, (
        "a schema parses completely: every field has one place and one meaning")
    assert free_fail > 0, (
        "free text fails outright when the words the parser hunts for are missing")
    assert free_false > 0, (
        "worse than failing: free text can parse WRONG, reading a reference "
        "number or a split thousands figure as the amount")

    # The structured twenty are machine-runnable as they stand: straight
    # into the miniledger with no human repair. The false matches are the
    # expensive side of free text - in sanctions screening, a mis-parsed
    # field is a false alarm and a manual review.
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    for payer in PAYERS:
        world.banks["Alder"].open_deposit(payer)
        world.endow("Alder", payer, 60_000)
    for payee in PAYEES:
        world.banks["Birch"].open_deposit(payee)
    for truth, iso, blob in rows:
        payer, payee, amount = parse_structured(iso)
        world.submit(amount, "Alder", payer, "Birch", payee)
    settled = world.settle()
    world.assert_world()
    assert settled == N_MESSAGES, (
        "structure is machine-runnable: all twenty settle with no human touch")
    print(f"machine run: {settled} of {N_MESSAGES} structured instructions "
          f"settled untouched; free text failed {free_fail} and lied {free_false}")
    print("structure is the precondition for machine-run payments")


if __name__ == "__main__":
    demo()
