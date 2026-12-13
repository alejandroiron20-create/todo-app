# Steps 1 and 2 – Models, validation and storage

*Translated from Spanish. Compiled afterwards from the agent's answers.*

## Step 1 – `feature/models-validation`
**Instruction:** implement only Step 1, with tests; run pytest; no commit or merge until approved.

**Agent delivered:** `todo/__init__.py`, `todo/models.py`, `todo/validation.py`, `tests/test_models_validation.py` and `pyproject.toml`.

**Our check:** `python -m pytest` → 107 passed. Commit `f59fae9`, merge `c40ffdf`.

**Deviations**
- `pyproject.toml` was not in the plan. It lets pytest find the package.
- Tests ran on Python 3.13, although 3.12 is required. Checked later in Docker with 3.12.

## Step 2 – `feature/storage`
**Instruction:** implement only Step 2, with tests; no commit or merge until approved.

**Agent delivered:** `todo/storage.py` (data file path, lazy load, atomic save, export, partial import) and `tests/test_storage.py` with 21 tests. Result: 128 passed.

## Finding: export could destroy the data file
**Question asked before the commit (suggested by Claude during review):**
> What happens if export receives the data file itself as PATH? Check it with a test. If it overwrites it, make it fail with StorageError without modifying anything, and add that test.

**Result:** the new test `test_export_to_data_file_itself_raises_without_modifying_store` showed that the store `{"next_id": ..., "tasks": [...]}` was overwritten by a plain list, with no error.

**Cause:** `export` did not compare its destination with the data file.

**Fix (by the agent):** `_is_same_path` compares resolved paths; `save_export` now raises `StorageError` before writing.

**Re-check:** 129 passed. Commit `47a2933`, merge `7b23922`.
