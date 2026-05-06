# Test Cases

This directory contains sample CSV inputs for manual verification of the payments engine.

## Running The Test Suite

From the repository root:

```bash
python tests/run_tests.py
```

Behavior:

- Runs `engine.py` against each CSV in `tests/`.
- Compares stdout against snapshots in `tests/expected/`.
- Prints `PASS` or `FAIL` per test.
- Prints a unified diff on failure.
- Exits non-zero if any test fails.

Notes:

- `tests/run_tests.py` works directly with a normal Python interpreter on Windows.

## 1) basic_deposits_withdrawals.csv

Covers:
- standard deposit processing
- successful withdrawal processing
- insufficient funds withdrawal (silently ignored)

Expected output:

```csv
client,available,held,total,locked
1,6.5000,0.0000,6.5000,false
2,3.8750,0.0000,3.8750,false
```

## 2) dispute_resolve_flow.csv

Covers:
- dispute against a valid deposit
- resolve of an active dispute
- funds returning from held to available

Expected output:

```csv
client,available,held,total,locked
1,7.0000,0.0000,7.0000,false
```

## 3) dispute_chargeback_flow.csv

Covers:
- dispute against a valid deposit
- chargeback of an active dispute
- account lock after chargeback
- post-lock deposit and withdrawal ignored

Expected output:

```csv
client,available,held,total,locked
1,1.2500,0.0000,1.2500,true
```

## 4) invalid_rows_and_duplicates.csv

Covers:
- duplicate deposit transaction ID ignored after first accepted record
- insufficient funds withdrawal ignored
- invalid transaction type ignored
- out-of-range client ID ignored
- negative amount ignored

Expected output:

```csv
client,available,held,total,locked
1,2.0000,0.0000,2.0000,false
```

## Validation Notes

- During execution validation, all four outputs matched expected snapshots after fixing one parser bug.
- Bug fixed: CSV headers with surrounding spaces (e.g. `type, client, tx, amount`) were not normalized, causing rows to be skipped.
- Final review fix: failed withdrawals for clients without an existing account no longer create empty accounts.
