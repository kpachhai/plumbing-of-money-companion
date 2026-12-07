"""miniledger's own conscience: run `python -m miniledger.checks`.

Every rule the library claims to enforce is exercised here, including the
refusals - a gate you have not watched failing is a gate you cannot trust,
and that goes for libraries too.
"""
from . import ASSET, Bank, LedgerError, World


def expect_raise(fn, needle: str, label: str) -> None:
    try:
        fn()
    except LedgerError as error:
        assert needle in str(error), f"{label}: wrong error: {error}"
        return
    raise AssertionError(f"{label}: expected a LedgerError and got none")


def main() -> None:
    world = World()
    first = world.admit(Bank("First National"))
    second = world.admit(Bank("Second City"))
    first.open_deposit("alice")
    second.open_deposit("bob")
    world.endow("First National", "alice", 500)
    world.endow("Second City", "bob", 200)

    # 1. Same-bank payment: two edits, one ledger, tier 1 asleep.
    first.open_deposit("carol")
    reserves_before = world.total_reserves()
    world.submit(120, "First National", "alice", "First National", "carol")
    assert world.settle() == 1
    assert first.balance("alice") == 380 and first.balance("carol") == 120
    assert world.total_reserves() == reserves_before

    # 2. Cross-bank payment: four edits, three ledgers, reserves conserved.
    world.submit(100, "First National", "alice", "Second City", "bob")
    world.settle()
    assert first.balance("alice") == 280 and second.balance("bob") == 300
    assert first.balance("reserves") == 400 and second.balance("reserves") == 300
    assert world.total_reserves() == reserves_before

    # 3. Refusal: overdraft never half-applies.
    expect_raise(
        lambda: world.submit(10_000, "First National", "alice", "Second City", "bob"),
        "REFUSED", "overdraft",
    )
    # Queue-aware refusal: two payments that fit alone but not together.
    world.submit(200, "First National", "alice", "Second City", "bob")
    expect_raise(
        lambda: world.submit(200, "First National", "alice", "First National", "carol"),
        "REFUSED", "queue-aware overdraft",
    )
    world.settle()

    # 4. Loans create deposits: both sides grow, no reserves move.
    loans_before = second.balance("loans")
    deposits_before = second.balance("bob")
    r = second.balance("reserves")
    second.lend("bob", 250)
    assert second.balance("loans") == loans_before + 250
    assert second.balance("bob") == deposits_before + 250
    assert second.balance("reserves") == r
    world.assert_world()

    # 5. Unbalanced postings and bad accounts raise loudly.
    expect_raise(lambda: first.post([("alice", -50)], memo="half a payment"),
                 "unbalanced", "unbalanced posting")
    expect_raise(lambda: first.post([("nobody", 1), ("reserves", 1)]),
                 "no account", "unknown account")
    expect_raise(lambda: first.open("reserves", ASSET), "already exists", "duplicate account")

    # 6. The world invariant notices a tier mismatch the instant one is forged.
    # Forge sheet-neutrally (reserves and equity together) so the bank's own
    # balance check stays quiet and only the cross-tier mirror can object.
    first.accounts["reserves"].balance += 1
    first.accounts["equity"].balance += 1
    expect_raise(world.assert_world, "tier mismatch", "tier mismatch")
    first.accounts["reserves"].balance -= 1
    first.accounts["equity"].balance -= 1
    world.assert_world()

    print("miniledger checks green: postings, tiers, refusals, loans, mismatch alarm")


if __name__ == "__main__":
    main()
