# Payments Engine

A Python payments engine that processes a transaction CSV and prints final account states.

## Problem Summary

Build a CLI payments engine that reads a CSV stream of transactions and writes final client account states to stdout.

- Input columns: `type`, `client`, `tx`, `amount`
- Output columns: `client`, `available`, `held`, `total`, `locked`
- Supported transaction types: `deposit`, `withdrawal`, `dispute`, `resolve`, `chargeback`

## Project Structure

- `engine.py` — CLI entrypoint and engine implementation
- `tests/` — Sample test CSV files
- `tests/run_tests.py` — Cross-platform snapshot test runner
- `tests/expected/` — Expected stdout snapshots for each test case
- `tests/README.md` — Test-case descriptions and expected outputs
- `README.md` — Project overview and documentation
- `AI_PROMPTS.md` — Log of AI prompts used throughout the project

## Usage

Run with a single input CSV argument:

```bash
python engine.py <input.csv>
```

On Windows with the launcher available:

```bash
py -3 engine.py <input.csv>
```

The program writes final account states to stdout in CSV format:

```csv
client,available,held,total,locked
```

If CLI usage or file reading fails, an error is written to stderr. Stdout still receives a valid CSV header.

Reviewer example:

```bash
python engine.py tests/basic_deposits_withdrawals.csv
```

## Implementation Decisions

### Separation of Concerns

- Parsing is isolated in `parse_row`, `parse_uint`, and `parse_amount`.
- Account mutation rules are isolated in `PaymentsEngine` methods.
- CSV output is isolated in `write_output` and `format_amount`.

### Core Data Structures

1. Accounts map

- `dict[int, Account]`
- `Account` fields: `available`, `held`, `locked`
- `total` is computed as `available + held`

2. Deposit index

- `dict[int, DepositRecord]`
- Only deposits are stored, since disputes reference deposits only.
- `DepositRecord` fields: `client`, `amount`, `disputed`

3. Processed transaction IDs

- `set[int]` for accepted deposits/withdrawals.
- Duplicate tx IDs are ignored after first valid occurrence.

### Transaction Handling Rules

- `deposit`: increases available; stored in deposit index.
- `withdrawal`: decreases available only when funds are sufficient.
- `dispute`: moves referenced deposit amount from available to held.
- `resolve`: moves disputed amount from held back to available.
- `chargeback`: removes disputed amount from held and permanently locks account.

### Streaming Strategy

- Input is read row-by-row using `csv.DictReader`.
- Rows are parsed and applied immediately.
- Raw rows are never retained in memory.
- Only account state and deposit lookup state are kept.

## Assumptions Implemented

1. Invalid or malformed rows are ignored.
2. Duplicate creation transaction IDs are ignored after first accepted record.
3. Dispute lifecycle applies to deposits only.
4. Accounts are auto-created on first valid deposit/withdrawal.
5. Amounts must be non-negative and have at most 4 decimal places.
6. Output amounts are formatted to exactly 4 decimal places.
7. Amount on dispute/resolve/chargeback rows is ignored.
8. Output is sorted by ascending client ID for deterministic results.

## Tests

Run the snapshot test suite from the repository root:

```bash
python tests/run_tests.py
```

See `tests/README.md` for sample input files and expected output snapshots.

The included files are:

- `tests/basic_deposits_withdrawals.csv`
- `tests/dispute_resolve_flow.csv`
- `tests/dispute_chargeback_flow.csv`
- `tests/invalid_rows_and_duplicates.csv`

## Getting Started

1. Run the engine with a CSV file:
	`python engine.py tests/basic_deposits_withdrawals.csv`
2. Run the regression suite:
	`python tests/run_tests.py`

## Notes

- Transaction IDs are globally unique per the spec; the engine enforces this by ignoring any tx ID seen more than once in deposit or withdrawal rows.
- The deposit index only stores deposits, not withdrawals. This is intentional: disputes can only reference deposits, so indexing withdrawals would waste memory with no benefit at scale.
- The engine is safe to embed in a concurrent server context because all state is contained within a single `PaymentsEngine` instance with no global mutable state.
