from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Dict, Iterator, Optional

FOUR_DP = Decimal("0.0001")
MAX_CLIENT_ID = 65535
MAX_TX_ID = 4294967295
VALID_TYPES = {"deposit", "withdrawal", "dispute", "resolve", "chargeback"}
MONEY_TYPES = {"deposit", "withdrawal"}


@dataclass
class Account:
    available: Decimal = Decimal("0")
    held: Decimal = Decimal("0")
    locked: bool = False

    @property
    def total(self) -> Decimal:
        return self.available + self.held


@dataclass
class DepositRecord:
    client: int
    amount: Decimal
    disputed: bool = False


@dataclass
class ParsedTx:
    tx_type: str
    client: int
    tx_id: int
    amount: Optional[Decimal] = None


class PaymentsEngine:
    def __init__(self) -> None:
        self.accounts: Dict[int, Account] = {}
        self.deposits: Dict[int, DepositRecord] = {}
        self.processed_tx_ids: set[int] = set()

    def process(self, tx: ParsedTx) -> None:
        if tx.tx_type == "deposit":
            self._apply_deposit(tx)
            return

        if tx.tx_type == "withdrawal":
            self._apply_withdrawal(tx)
            return

        if tx.tx_type == "dispute":
            self._apply_dispute(tx)
            return

        if tx.tx_type == "resolve":
            self._apply_resolve(tx)
            return

        if tx.tx_type == "chargeback":
            self._apply_chargeback(tx)

    def _get_or_create_account(self, client_id: int) -> Account:
        account = self.accounts.get(client_id)
        if account is None:
            account = Account()
            self.accounts[client_id] = account
        return account

    def _apply_deposit(self, tx: ParsedTx) -> None:
        if tx.tx_id in self.processed_tx_ids:
            return

        account = self._get_or_create_account(tx.client)
        if account.locked:
            return

        amount = tx.amount
        if amount is None:
            return

        account.available += amount
        self.deposits[tx.tx_id] = DepositRecord(client=tx.client, amount=amount)
        self.processed_tx_ids.add(tx.tx_id)

    def _apply_withdrawal(self, tx: ParsedTx) -> None:
        if tx.tx_id in self.processed_tx_ids:
            return

        account = self.accounts.get(tx.client)
        if account is None:
            return

        if account.locked:
            return

        amount = tx.amount
        if amount is None:
            return

        if account.available < amount:
            return

        account.available -= amount
        self.processed_tx_ids.add(tx.tx_id)

    def _apply_dispute(self, tx: ParsedTx) -> None:
        account = self.accounts.get(tx.client)
        if account is None or account.locked:
            return

        deposit = self.deposits.get(tx.tx_id)
        if deposit is None or deposit.client != tx.client or deposit.disputed:
            return

        account.available -= deposit.amount
        account.held += deposit.amount
        deposit.disputed = True

    def _apply_resolve(self, tx: ParsedTx) -> None:
        account = self.accounts.get(tx.client)
        if account is None or account.locked:
            return

        deposit = self.deposits.get(tx.tx_id)
        if deposit is None or deposit.client != tx.client or not deposit.disputed:
            return

        account.held -= deposit.amount
        account.available += deposit.amount
        deposit.disputed = False

    def _apply_chargeback(self, tx: ParsedTx) -> None:
        account = self.accounts.get(tx.client)
        if account is None or account.locked:
            return

        deposit = self.deposits.get(tx.tx_id)
        if deposit is None or deposit.client != tx.client or not deposit.disputed:
            return

        account.held -= deposit.amount
        deposit.disputed = False
        account.locked = True


def parse_amount(raw_amount: str) -> Optional[Decimal]:
    value = raw_amount.strip()
    if value == "":
        return None

    try:
        amount = Decimal(value)
    except InvalidOperation:
        return None

    if not amount.is_finite() or amount < 0:
        return None

    exponent = amount.as_tuple().exponent
    if exponent < -4:
        return None

    return amount.quantize(FOUR_DP)


def parse_uint(value: str, max_value: int) -> Optional[int]:
    stripped = value.strip()
    if stripped == "":
        return None
    if not stripped.isdigit():
        return None

    parsed = int(stripped)
    if parsed > max_value:
        return None
    return parsed


def parse_row(row: dict[str, str]) -> Optional[ParsedTx]:
    tx_type = (row.get("type") or "").strip().lower()
    if tx_type not in VALID_TYPES:
        return None

    client = parse_uint(row.get("client") or "", MAX_CLIENT_ID)
    tx_id = parse_uint(row.get("tx") or "", MAX_TX_ID)
    if client is None or tx_id is None:
        return None

    if tx_type in MONEY_TYPES:
        amount = parse_amount(row.get("amount") or "")
        if amount is None:
            return None
        return ParsedTx(tx_type=tx_type, client=client, tx_id=tx_id, amount=amount)

    return ParsedTx(tx_type=tx_type, client=client, tx_id=tx_id)


def read_transactions(file_path: str) -> Iterator[ParsedTx]:
    with open(file_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            normalized = {(key or "").strip().lower(): (value or "") for key, value in row.items()}
            parsed = parse_row(normalized)
            if parsed is None:
                continue
            yield parsed


def format_amount(amount: Decimal) -> str:
    return f"{amount.quantize(FOUR_DP):.4f}"


def write_output(accounts: Dict[int, Account]) -> None:
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["client", "available", "held", "total", "locked"])

    for client_id in sorted(accounts):
        account = accounts[client_id]
        writer.writerow(
            [
                client_id,
                format_amount(account.available),
                format_amount(account.held),
                format_amount(account.total),
                str(account.locked).lower(),
            ]
        )


def run_engine(file_path: str) -> PaymentsEngine:
    engine = PaymentsEngine()
    for transaction in read_transactions(file_path):
        engine.process(transaction)
    return engine


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python engine.py <input.csv>", file=sys.stderr)
        write_output({})
        return 1

    input_file = argv[1]

    try:
        engine = run_engine(input_file)
    except FileNotFoundError:
        print(f"Error: input file not found: {input_file}", file=sys.stderr)
        write_output({})
        return 1
    except OSError as exc:
        print(f"Error: could not read input file: {exc}", file=sys.stderr)
        write_output({})
        return 1

    write_output(engine.accounts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
