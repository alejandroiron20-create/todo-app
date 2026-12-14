# Phase 6 – GitFlow and Project-History Audit

**Date:** 2026-12-14  
**Repository:** `todo-app`  
**Written by:** `jorgemoorera` with Antigravity on his own account (the quota is per account, so his still worked after `alejandroiron20-create` hit the limit).  
**Local baseline inspected:** branch `develop` at `d7f4008` (`origin/develop`), local `main` at `e2dcb7a`, remote `origin/main` at `a76d51e`  
**Purpose:** Audit the actual Git history, branch/tag lifecycle, GitFlow deviations, and authorship boundaries across all project phases for the team report and presentation.

---

## 1. Summary of Verified State

- **Default / Production branch (`main`):**
  - Local `main` points to `e2dcb7a` (`Merge branch 'develop'`).
  - Remote `origin/main` points to `a76d51e` (`Merge pull request #1 from alejandroiron20-create/feature/acceptance-checks`), which is ahead of `origin/develop` (`d7f4008`).
- **Integration branch (`develop`):**
  - Local `develop` and `origin/develop` both point to `d7f4008` (`Add Docker verification results (19/19) and fix check script`).
- **Release tags:**
  - `v1.0.0` (annotated tag `49fccdb`) -> commit `7a336cd` (`Release 1.0.0`)
  - `v1.1.0` (annotated tag `a88d246`) -> commit `3ef0885` (`Release 1.1.0`)
- **Hotfix branches:**
  - None created (`0` `hotfix/*` branches), because no real production defect was released.
- **Key GitFlow finding:**
  - `feature/acceptance-checks` (`e3329a4`) was merged directly into `origin/main` via GitHub PR #1 (`a76d51e`) without appearing first on `origin/develop` (`d7f4008`). Consequently, `evidence/11-independent-acceptance-checks.md` exists on `origin/main` and `origin/feature/acceptance-checks`, but is absent from `origin/develop`.

---

## 2. Exact Branch, Release, and Commit Sequence

All commits, branches, and tags below are taken directly from `git log`, `git show-ref`, and `git show --stat`.

| Phase / Step | Branch / Tag | Key Commit(s) | Summary & Verified Scope |
|---|---|---|---|
| Initial setup | `main` | `e62e50f`, `a806b08` | `Initial commit` (`README.md`) and `Add files via upload` (`requirements.md`, `implementation-plan.md`). |
| Phase 3: Review & clarify | `feature/clarify-requirements` -> `develop` | `2acd822` -> `26609a9`, `1e75450` | Clarified `requirements.md` and `implementation-plan.md` after pre-coding review (`2acd822`), merged into `develop` (`26609a9`), and added `evidence/01-revision.md` (`1e75450`). |
| Step 1: Models & validation | `feature/models-validation` -> `develop` | `f59fae9` -> `c40ffdf`, `0b87fff` | Added `todo/__init__.py`, `todo/models.py`, `todo/validation.py`, `tests/test_models_validation.py`, `pyproject.toml`, `.gitignore` (`107` tests passed); merged into `develop` (`c40ffdf`); updated evidence (`0b87fff`). |
| Step 2: Storage, export & import | `feature/storage` -> `develop` | `47a2933` -> `7b23922`, `d509684` | Added `todo/storage.py` and `tests/test_storage.py`, including `_is_same_path` export-overwrite protection (`129` tests passed); merged into `develop` (`7b23922`); updated evidence (`d509684`). |
| Step 3: Service, filter & sort | `feature/service` -> `develop` | `1d8f165` -> `e98668f` | Added `todo/service.py` and `tests/test_service.py` (`146` tests passed); merged into `develop` (`e98668f`). |
| Step 4: CLI & e2e tests | `feature/cli` -> `develop` | `385f3fd` -> `6a0a0d4` | Added `todo/__main__.py`, `todo/cli.py`, and `tests/test_cli.py`; merged into `develop` (`6a0a0d4`). Manual push performed after agent quota limit. |
| Step 5: Docker & README | `feature/docker` -> `develop` | `99cb850` -> `21fb302`, `1f6033a` | Added `Dockerfile`, `.dockerignore`, and `README.md` (`99cb850`); merged into `develop` (`21fb302`); added `evidence/05-docker.md` and `evidence/06-limite-cuota.md` (`1f6033a`, also tip of `origin/release/1.0.0`). `163` tests passed in Docker. |
| Release 1.0.0 | `release/1.0.0` -> `main` (`v1.0.0`) -> `develop` | `7a336cd` (tag `v1.0.0`), `c080a09` | Merged `1f6033a` into `main` (`7a336cd`), tagged `v1.0.0` (`49fccdb`), and merged `release/1.0.0` / `main` back into `develop` (`c080a09`, parents `1f6033a` and `7a336cd`). |
| Post-1.0.0 feature: Search (R13) | `feature/search` -> `develop` | `d38cb47` -> `6929049`, `f9839a4` | Added `--search` text search to `list` across `todo/cli.py`, `todo/service.py`, `todo/validation.py`, `tests/test_cli.py`, `requirements.md`, and `README.md` (`164` tests passed); merged into `develop` (`6929049`); added release/search evidence (`f9839a4`, also tip of `origin/release/1.1.0`). |
| Release 1.1.0 | `release/1.1.0` -> `main` (`v1.1.0`) -> `develop` | `3ef0885` (tag `v1.1.0`), `b8f5e84` | Merged `f9839a4` into `main` (`3ef0885`), tagged `v1.1.0` (`a88d246`), and merged back into `develop` (`b8f5e84`, parents `f9839a4` and `3ef0885`). |
| Evidence translation & sync | `develop` -> `main` | `5f93671`, `8df7389` -> `b8ff369` | Added `09-release-1.1.0.md` (`5f93671`), translated/completed evidence files `01`–`09` (`8df7389`), and merged `develop` into `main` (`b8ff369`). |
| Phase 4: Docker verification | `feature/docker-verification` / `develop` -> `main` | `7b6ab59`, `d7f4008` -> `e2dcb7a` | Updated `README.md` with `TODO_DATA_FILE` and local usage, added `verify-docker.ps1` / `verify-docker.bat` (`7b6ab59`), fixed script A13 handling and recorded `19/19` passing checks & `164` pytest inside Docker (`d7f4008`), and merged `develop` into `main` (`e2dcb7a`). |
| Independent acceptance checks | `feature/acceptance-checks` -> `origin/main` (PR #1) | `e3329a4` -> `a76d51e` | Branched from `d7f4008`, added `evidence/11-independent-acceptance-checks.md` (`e3329a4`), and merged directly into `origin/main` via Pull Request #1 (`a76d51e`, parents `e2dcb7a` and `e3329a4`). |

---

## 3. GitFlow Compliance and Observed Deviations

The project followed standard GitFlow closely for core development and releases (`main` + `develop` + `feature/*` + `release/*` + annotated version tags `v1.0.0` and `v1.1.0`, merging releases back into `develop`), with the following concrete deviations observed in the repository history:

1. **`feature/acceptance-checks` merged directly into `origin/main` without passing through `develop` (primary finding):**
   - Commit `e3329a4` (`Add evidence 11`) was branched from `d7f4008` (`origin/develop`) and merged directly into `origin/main` via GitHub PR #1 (`a76d51e`, parents `e2dcb7a` and `e3329a4`).
   - It was never merged into `origin/develop` (`d7f4008`), leaving `origin/main` ahead of `origin/develop` and causing `evidence/11-independent-acceptance-checks.md` to be missing on `develop`.
   - Impact assessment: low technical risk because PR #1 touched only `evidence/11-independent-acceptance-checks.md` (`65` insertions, no code/test changes), though it breaks the GitFlow rule that feature branches merge into `develop` first and reach `main` only via `release/*` (or `hotfix/*`).

2. **Direct `develop` -> `main` merges outside `release/*` branches (`b8ff369`, `e2dcb7a`):**
   - After `v1.1.0` (`3ef0885`), `develop` was merged directly into `main` twice without creating a `release/*` branch or version tag:
     - `b8ff369` (`Merge develop into main: add translated evidence`)
     - `e2dcb7a` (`Merge branch 'develop'`)
   - Notably, `e2dcb7a` brought documentation updates in `README.md` (`7b6ab59`, adding `TODO_DATA_FILE` and non-Docker usage) onto `main` after `v1.1.0` without bumping a release tag.

3. **`feature/docker-verification` commits share the same linear tip as `develop` (`d7f4008`):**
   - Commits `7b6ab59` and `d7f4008` appear directly on `origin/develop` and `origin/feature/docker-verification` (identical commit `d7f4008`) without a `--no-ff` merge commit, unlike earlier feature branches (`26609a9`, `c40ffdf`, `7b23922`, `e98668f`, `6a0a0d4`, `21fb302`, `6929049`).

4. **`release/1.0.0` and `release/1.1.0` tips placed on `develop`'s commit chain:**
   - Commits `1f6033a` (`origin/release/1.0.0`) and `f9839a4` (`origin/release/1.1.0`) sit directly in `develop`'s history prior to merging into `main` (`7a336cd`, `3ef0885`) and merging back into `develop` (`c080a09`, `b8f5e84`).

5. **No `hotfix/*` branches were needed:**
   - Zero `hotfix/*` branches exist because no real production defect was released.
   - Issues discovered during the project were handled before release or did not affect released application behavior:
     - `export` overwriting the store if given the data file path was caught during Step 2 review and fixed before committing (`47a2933`).
     - The `add --title ""` PowerShell discrepancy (`04-cli.md`, `11-independent-acceptance-checks.md`) is a PowerShell argument-quoting behavior (`--title=""` works as specified with exit code `1`).
     - The missing A13 summary row in the first Docker script run was a PowerShell array-unwrapping bug in `evidence/verify-docker.ps1`, fixed in `d7f4008`.

6. **Unmerged / retained remote branches and minor template leftovers:**
   - Remote branches `origin/feature/*` (9 branches) and `origin/release/*` (2 branches) were kept on `origin` for audit traceability rather than deleted after merge.
   - On `origin/main`, `evidence/11-independent-acceptance-checks.md` still retains `[[FILL: ...]]` wrapper markers around the recorded values (`[[FILL: Docker version 29.10.1, build c48360f]]`, `[[FILL:164 passed in 3.29s]]`, `[[FILL: 2]]`).
   - *Update (14 Dec):* these markers and the `v1.1.0` hash in this file were fixed later in PR #3 (`40cc151`) and reached `main` with PR #4 (`ac3a7e4`).

---

## 4. Authorship and Responsibility Breakdown

| Role / Contributor | What They Did (Verified in Git & `evidence/`) |
|---|---|
| **AI Coding Agent (Antigravity)** | Reviewed `requirements.md` and `implementation-plan.md` pre-coding (`01-review.md`); implemented Steps 1–4 code and tests (`todo/*.py`, `tests/test_*.py`, `pyproject.toml`, `.gitignore`) in `f59fae9`, `47a2933`, `1d8f165`, `385f3fd`, including `_is_same_path` fix in `todo/storage.py`; hit quota limits at Step 4 push and Step 5 start (`06-quota-limit.md`). In Phase 6, authored this audit (`evidence/12-gitflow-audit.md`) strictly from repository facts. |
| **`alejandroiron20-create` (Teammate, with Claude assistance where noted)** | Initialized repo (`e62e50f`, `a806b08`); reviewed agent's Phase 3 findings with Claude's help, caught missed A7 error-message mismatch (`01-review.md`), clarified `requirements.md` & `implementation-plan.md` (`2acd822`), and prompted Step 2 `export` self-overwrite test (`02-models-validation-storage.md`); reviewed/committed/merged Steps 1–4 and pushed manually after agent quota exhaustion (`04-cli.md`, `06-quota-limit.md`); authored Step 5 (`Dockerfile`, `.dockerignore`, initial `README.md`, `99cb850`) and R13 text search (`d38cb47`, with Claude's help per `08-search.md`); executed releases `v1.0.0` (`7a336cd`) and `v1.1.0` (`3ef0885`) and translated/completed evidence `01`–`09` (`8df7389`, `b8ff369`). |
| **`jorgealperezt-stack` (Jorge, with Claude assistance on check script)** | Audited Docker & README compliance against `requirements.md` (`10-docker-review.md`); added `TODO_DATA_FILE` and local non-Docker usage to `README.md` (`7b6ab59`); created `verify-docker.ps1` / `verify-docker.bat`, fixed the A13 PowerShell script bug (`d7f4008`), verified `19/19` Docker checks and `164` pytest tests in Docker (`10-docker-verification.md`, `10-docker-verification-log.txt`), and merged `develop` into `main` (`e2dcb7a`). |
| **`Aridane` / `aridanehn2007-prog` (Teammate)** | Performed independent manual Docker acceptance, persistence, export/import, and validation checks on `d7f4008` (`11-independent-acceptance-checks.md`, `e3329a4`), independently confirmed PowerShell `add --title ""` behavior, and merged PR #1 (`a76d51e`) into `origin/main`. |
| **Plan, Review & GitFlow Audit** | Pre-coding spec/plan audit (`01-review.md`, `2acd822`), step-by-step code & test reviews (`02`–`04`), Docker/README audit (`10-docker-review.md`, `10-docker-verification.md`), independent acceptance audit (`11-independent-acceptance-checks.md`), and this Phase 6 GitFlow/history audit (`12-gitflow-audit.md`). |

---

## 5. Exact Command Outputs & Evidence References

### `git status`
```text
On branch develop
Your branch is up to date with 'origin/develop'.

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	"ersjorgeDownloadsto-do listtodo-app\357\200\242"

nothing added to commit but untracked files present (use "git add" to track)
```

### `git branch -a`
```text
* develop
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/develop
  remotes/origin/feature/acceptance-checks
  remotes/origin/feature/clarify-requirements
  remotes/origin/feature/cli
  remotes/origin/feature/docker
  remotes/origin/feature/docker-verification
  remotes/origin/feature/models-validation
  remotes/origin/feature/search
  remotes/origin/feature/service
  remotes/origin/feature/storage
  remotes/origin/main
  remotes/origin/release/1.0.0
  remotes/origin/release/1.1.0
```

### `git tag` and `git show-ref --tags -d`
```text
v1.0.0
v1.1.0

49fccdb655604ef12e83a359d811376bf49ae675 refs/tags/v1.0.0
7a336cd4cb05600dfae4908c4d28e7c0e9408f02 refs/tags/v1.0.0^{}
a88d2465773aaeab1b96175049616da3b44fc0a4 refs/tags/v1.1.0
3ef088552fccb65a08bf95359d5e6180c9bdce67 refs/tags/v1.1.0^{}
```

### `git log --oneline --graph --all -n 25`
```text
*   a76d51e Merge pull request #1 from alejandroiron20-create/feature/acceptance-checks
|\  
| * e3329a4 Add evidence 11
* | e2dcb7a Merge branch 'develop'
|\| 
| * d7f4008 Add Docker verification results (19/19) and fix check script
| * 7b6ab59 Add TODO_DATA_FILE and local usage to README, add Docker check script
* | b8ff369 Merge develop into main: add translated evidence
|\| 
| * 8df7389 Translate and complete evidence
| * 5f93671 Add evidence for release 1.1.0
| *   b8f5e84 Merge release 1.1.0 back into develop
| |\  
| |/  
|/|   
* | 3ef0885 Release 1.1.0
|\| 
| * f9839a4 Add evidence for release 1.0.0 and search
| *   6929049 Merge branch 'feature/search' into develop
| |\  
| | * d38cb47 Add text search to list (R13)
| |/  
| *   c080a09 Merge release 1.0.0 back into develop
| |\  
| |/  
|/|   
* | 7a336cd Release 1.0.0
|\| 
| * 1f6033a Add evidence for Docker and quota limit
| *   21fb302 Merge branch 'feature/docker' into develop
| |\  
| | * 99cb850 Add Dockerfile and README (Step 5)
| |/  
| *   6a0a0d4 Merge branch 'feature/cli' into develop
| |\  
| | * 385f3fd Implement CLI entry point and end-to-end tests (Step 4)
| |/  
| *   e98668f Merge branch 'feature/service' into develop
| |\  
| | * 1d8f165 Implement task service, filtering, and sorting (Step 3)
| |/  
| * d509684 Update evidence
| *   7b23922 Merge branch 'feature/storage' into develop
| |\  
| | * 47a2933 Implement JSON storage, export, and partial import (Step 2)
| |/  
```

### `git log --oneline origin/develop..origin/main`
```text
a76d51e Merge pull request #1 from alejandroiron20-create/feature/acceptance-checks
e3329a4 Add evidence 11
e2dcb7a Merge branch 'develop'
b8ff369 Merge develop into main: add translated evidence
```

### Existing Evidence References in `evidence/`
- On `develop` (`d7f4008`):
  - `01-review.md`, `02-models-validation-storage.md`, `03-service.md`, `04-cli.md`, `05-docker.md`, `06-quota-limit.md`, `07-release-1.0.0.md`, `08-search.md`, `09-release-1.1.0.md`, `10-docker-review.md`, `10-docker-verification.md`, `10-docker-verification-log.txt`, `image.png`, `verify-docker.bat`, `verify-docker.ps1`.
- On `origin/main` (`a76d51e`) only (via PR #1 / `e3329a4`):
  - `11-independent-acceptance-checks.md`.
- Added in Phase 6 on `develop`:
  - `12-gitflow-audit.md` (this audit).
