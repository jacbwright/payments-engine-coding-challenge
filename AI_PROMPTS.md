# AI Prompts Log

A running log of AI prompts used with Claude Code during this project.

---

_Add new prompts below as the project progresses._

## Prompt 1 - 2026-05-06

You are helping build a simple payments engine in Python. Before writing any code, I'd like you to think through the design with me.

Context:
We need to process a series of financial transactions from a CSV file and output the resulting state of all client accounts. The engine must handle five transaction types: deposits, withdrawals, disputes, resolves, and chargebacks. The last three form a lifecycle - a deposit can be disputed, then either resolved (returned to normal) or charged back (funds removed and account frozen).

Input: A CSV with columns: type, client, tx, amount.
Output: A CSV to stdout with columns: client, available, held, total, locked.

Key constraints to keep in mind:
Client IDs are unsigned 16-bit integers, transaction IDs are unsigned 32-bit integers.
Amounts have up to 4 decimal places of precision.
Transaction IDs are globally unique.
Disputes, resolves, and chargebacks reference transactions by ID and carry no amount field.
Insufficient funds should cause a withdrawal to silently fail.
A chargeback locks the account permanently.
The input file could be very large.
The program takes the input filename as its only CLI argument and writes to stdout.

Before writing any code, please:
Describe the core data structures you'd use to represent client accounts and transaction history.
Identify the key edge cases in the dispute/resolve/chargeback lifecycle.
Explain how you'd approach handling very large CSV files.
Flag any assumptions you plan to make.

Logging & Documentation:
As we work through this together, please maintain two files:
AI_PROMPTS.md: log each prompt I give you in order as we go.
README.md: update with relevant context as the project takes shape (design decisions, assumptions, usage instructions, etc.).

## Prompt 2 - 2026-05-06

I like the design, and all of the assumptions you stated are correct. For the tx index, let's only store deposits since disputes can only reference deposits. Let's proceed with implementing this solution with the following expectations:

Structure:
A single entrypoint script: engine.py.
Parsing, account logic, and output should be distinct.
Functions and classes should be small and clearly named.

CLI:
Accept the input CSV filename as the only argument.
Write results to stdout.
Errors should go to stderr and never interrupt stdout output.

Testing:
Create a 'tests' directory with at least 3 sample CSV input files covering: basic deposits and withdrawals, the full dispute to resolve flow, and the full dispute to chargeback flow.
Include a tests/README.md briefly explaining what each test case covers and the expected output.

## Prompt 3 - 2026-05-06

Let's validate the engine actually runs and outputs match expectations:

1. Run the engine against each of the three test CSV files and capture the actual stdout output. If any output doesn't match the expected output documented in tests/README.md, fix the engine and document what was wrong.

2. Create a test runner script at tests/run_tests.sh that:
Runs engine.py against each test CSV.
Compares actual stdout to a stored expected output file (e.g. tests/expected/basic_deposits_withdrawals.txt).
Prints PASS or FAIL for each test case with a diff on failure.
Exits with a non-zero code if any test fails.

3. Create the expected output files in tests/expected/ based on the actual verified outputs from step 1.

## Prompt 4 - 2026-05-06

Show me the actual output. The summary of step 1 showed empty rows for all three test CSV outputs. Print the actual stdout content from each test run directly in your response so I can verify the numbers look correct.

Let's create tests/run_tests.py as an alternative to run_tests.sh that works without Git Bash or WSL. The same PASS/FAIL with diff behavior should apply. Confirm all four tests pass using the Python test runner and show me the terminal output.

## Prompt 5 - 2026-05-06

We can remove run_tests.sh now FYI, as it's no longer needed.

## Prompt 6 - 2026-05-06

Cool - all 4 tests are passing with verified outputs. Pplease do a final review:

CLI verification: show me the exact command to run the engine as a reviewer would and confirm it writes only to stdout with errors going to stderr.

Code review: do a self-review of engine.py and flag anything that could be improved around readability, edge case handling, or robustness. Fix anything you find.

README final check: confirm the README includes project overview, how to run the engine, how to run the test suite, key design decisions, and documented assumptions. Add anything missing.

Repo hygiene: confirm there are no commented-out code, stale references, etc. left anywhere in the project.

Verify AI_PROMPTS.md: confirm all prompts from this session are logged in order.

Once everything looks clean, give me a final summary of the project structure so I can do a last review before submitting.
