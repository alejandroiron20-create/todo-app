# Phase 3 – Agent review before coding (13/12/2026)

*Translated from Spanish. Command output is kept as it was.*

## Instruction given to the agent
> Read requirements.md and implementation-plan.md. Do not write or modify code yet. Tell me which ambiguities, contradictions or problems you see.

## Agent's answer (summary translation)
**Direct contradictions**
1. A missing data file: R9/A2 treat it as an empty list, but R12 reads as if it were an error.
2. Exit codes 1 and 2: it was not defined which values argparse checks (code 2) and which validation.py checks (code 1).
3. The plan listed `export` as a mutation, although it does not change the store.

**Ambiguities**
- No order defined for `--sort status`.
- Store JSON keys and import rules (optional fields, null, status, trimming, extra fields, wrong types) not fixed.
- `--due none` (case, use in `add`), `edit` with no options, error precedence and invalid id format not defined.
- `list` output for empty filter results, tasks without date and invalid filters not defined.
- Output streams and messages for `add`, `edit`, `complete` and `import` not defined.
- Unclear how strictly the stored file must be validated on load.

**Minor problems**
- Leftover `[cite: ...]` marks in the plan.
- Unclear Docker scope in Step 5.
- `TODO_DATA_FILE=""` and missing parent folders in `export` not defined.

## Missed by the agent
A7 expected `task 99 does not exist`, while R8 and the plan said `task ID does not exist`. The agent did not report it. It was detected while reviewing its answer with Claude's help.

## Decisions sent to the agent
Drafted with Claude's help and approved by us:
1. A missing data file is an empty list; R12's missing-file error applies only to `import`.
2. argparse checks syntax only (code 2); validation.py checks all values (code 1).
3. `--sort status`: pending before completed.
4. Store: `{"next_id": 1, "tasks": []}`. Import requires only `title`, trims it, keeps `status`, ignores extra fields, rejects wrong types.
5. `none` only in `edit --due`, lowercase. `edit` with no options is an error. Error order: id format, existence, fields.
6. Empty filter results print `No tasks.`; a missing date is shown as `-`.
7. `add` prints only the id; `edit` and `complete` a short confirmation; rejected imports go to stderr, exit code 0.
8. The store is fully validated on load (unique ids, `next_id` above the maximum).
9. `export` is not a mutation and creates no folders; an empty `TODO_DATA_FILE` uses the default path.
10. Dockerfile and README are required; remove the `[cite]` marks.
11. Message: `Error: task <id> does not exist`.

## Result
Commit `2acd822` on `feature/clarify-requirements`, merged into `develop` (`26609a9`). The agent left `evidence/` untracked, so we asked for a separate commit (`1e75450`).

![Git status and log after the merge](image.png)
