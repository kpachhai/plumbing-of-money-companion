"""Lesson 13: chargebacks - a reversal is new entries, never an eraser."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank, LedgerError

PURCHASE = 100
INTERCHANGE = 2   # kept by the issuer, the cardholder's bank
MARGIN = 1        # kept by the acquirer, the merchant's bank
FEES_KEPT = INTERCHANGE + MARGIN


class Dispute:
    """One card purchase walking the dispute state machine on a shared World.

    PURCHASED -> DISPUTED -> (REPRESENTED | CHARGED_BACK)

    REPRESENTED means the merchant fought the dispute and won: no money
    moves. CHARGED_BACK means the cardholder won: the cleared purchase is
    reversed back through the same four-party chain, except the fees,
    which stay where they landed. Real schemes also credit the cardholder
    provisionally while the dispute runs; this toy moves money once, at
    the final ruling, to keep the reversal readable.
    """

    TRANSITIONS = {
        "PURCHASED": {"DISPUTED"},
        "DISPUTED": {"REPRESENTED", "CHARGED_BACK"},
    }

    def __init__(self, world: World, amount: int):
        self.world = world
        self.amount = amount
        self.entries: list[str] = []   # memo log: proof nothing is deleted
        self.state = "PURCHASED"
        self._post_purchase()

    # -- the rules ----------------------------------------------------------
    def _move(self, new_state: str) -> None:
        if new_state not in self.TRANSITIONS.get(self.state, set()):
            raise LedgerError(
                f"rules-based means rules: {self.state} cannot jump to {new_state}")
        self.state = new_state

    def dispute(self) -> None:
        self._move("DISPUTED")

    def represent(self) -> None:
        """The merchant wins: the dispute dies and no money moves."""
        self._move("REPRESENTED")

    def charge_back(self) -> None:
        """The cardholder wins: reverse the money, keep the fees."""
        self._move("CHARGED_BACK")
        self._post_reversal()

    # -- the postings -------------------------------------------------------
    def _post(self, ledger, legs, memo: str) -> None:
        ledger.post(legs, memo=memo)
        self.entries.append(memo)

    def _post_purchase(self) -> None:
        """The cleared purchase: four parties, fees skimmed along the way."""
        issuer = self.world.banks["Ivy"]
        acquirer = self.world.banks["Acorn"]
        cb = self.world.central_bank
        sent_on = self.amount - INTERCHANGE    # what the issuer sends on
        to_merchant = sent_on - MARGIN         # what reaches the merchant
        self._post(issuer,
                   [("carol", -self.amount), ("reserves", -sent_on),
                    ("equity", INTERCHANGE)],
                   "purchase: issuer leg")
        self._post(cb,
                   [(cb.line("Ivy"), -sent_on), (cb.line("Acorn"), sent_on)],
                   "purchase: reserve leg")
        self._post(acquirer,
                   [("reserves", sent_on), ("mercury", to_merchant),
                    ("equity", MARGIN)],
                   "purchase: acquirer leg")
        self.world.assert_world()

    def _post_reversal(self) -> None:
        """The chargeback: the full amount back through the same chain."""
        issuer = self.world.banks["Ivy"]
        acquirer = self.world.banks["Acorn"]
        cb = self.world.central_bank
        self._post(acquirer,
                   [("mercury", -self.amount), ("reserves", -self.amount)],
                   "chargeback: acquirer leg")
        self._post(cb,
                   [(cb.line("Acorn"), -self.amount),
                    (cb.line("Ivy"), self.amount)],
                   "chargeback: reserve leg")
        self._post(issuer,
                   [("reserves", self.amount), ("carol", self.amount)],
                   "chargeback: issuer leg")
        self.world.assert_world()


def demo() -> None:
    world = World()
    for name in ("Ivy", "Acorn"):
        world.admit(Bank(name))
    world.banks["Ivy"].open_deposit("carol")
    world.banks["Acorn"].open_deposit("mercury")
    world.endow("Ivy", "carol", 500)
    world.endow("Acorn", "mercury", 500)
    carol_start = world.banks["Ivy"].balance("carol")
    mercury_start = world.banks["Acorn"].balance("mercury")
    issuer_equity_start = world.banks["Ivy"].balance("equity")
    acquirer_equity_start = world.banks["Acorn"].balance("equity")

    lifecycle = Dispute(world, PURCHASE)
    entries_after_purchase = len(lifecycle.entries)
    received = world.banks["Acorn"].balance("mercury") - mercury_start
    assert received == PURCHASE - FEES_KEPT, (
        "the merchant never receives the sticker price: fees come off on the way in")
    print(f"{lifecycle.state}: carol paid {PURCHASE}, mercury received "
          f"{received}, fees skimmed {FEES_KEPT}")

    try:
        lifecycle.charge_back()
    except LedgerError as error:
        print(f"refused: {error}")
    else:
        raise AssertionError("the state machine must refuse PURCHASED -> CHARGED_BACK")

    lifecycle.dispute()
    world.assert_world()
    print(f"{lifecycle.state}: carol disputes the purchase; the books still balance")

    lifecycle.charge_back()
    print(f"{lifecycle.state}: final ruling for the cardholder; money reversed, fees kept")

    assert world.banks["Ivy"].balance("carol") == carol_start, (
        "the cardholder is made whole: the reversal returns the full purchase amount")
    cash_delta = world.banks["Acorn"].balance("mercury") - mercury_start
    assert cash_delta == -FEES_KEPT, (
        "fees are never returned: the merchant's cash ends down by exactly the fees kept")
    merchant_net = cash_delta - PURCHASE   # the goods went out at the sale
    assert merchant_net == -(PURCHASE + FEES_KEPT), (
        "a lost dispute costs the merchant the goods, the money and the fees")
    assert world.banks["Ivy"].balance("equity") - issuer_equity_start == INTERCHANGE, (
        "the issuer keeps its interchange whatever the ruling")
    assert world.banks["Acorn"].balance("equity") - acquirer_equity_start == MARGIN, (
        "the acquirer keeps its margin whatever the ruling")
    assert len(lifecycle.entries) > entries_after_purchase, (
        "nothing was deleted: the reversal ADDED entries to the ledger")
    world.assert_world()
    print(f"mercury's cash: {cash_delta:+d}; with the goods gone, net {merchant_net:+d}")
    print("a chargeback is a rules-based reversal: compensating entries move "
          "the money back, and nothing is ever deleted")


if __name__ == "__main__":
    demo()
