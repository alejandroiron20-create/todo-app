# Step 3 – Task service, filtering and sorting

*Translated from Spanish. Compiled afterwards from the agent's answers.*

## Instruction
Implement only Step 3 on `feature/service`, with tests; run pytest; no commit or merge until approved.

## Agent delivered
- `todo/service.py`: `TaskNotFoundError`, `CompleteResult`, add, edit (strict error order, no partial save), idempotent complete, pure filter and sort functions, export and import entry points.
- `tests/test_service.py`: 17 tests (A1–A7, non-reused ids, error order, combined filters, four sort orders).

## Result
146 passed (129 previous + 17 new). Commit `1d8f165`, merge `e98668f`.
