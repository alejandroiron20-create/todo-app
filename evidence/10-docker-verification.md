# Phase 4 - Docker and verification

*Generated automatically by `evidence/verify-docker.ps1`. Run on my PC with Docker Desktop. The full output of every command is in `10-docker-verification-log.txt`.*

- Date: 2026-12-14 11:39
- Docker server: 29.10.1
- Code verified: branch `feature/docker-verification`, commit `7b6ab59`
- Result: **19 of 19 checks passed**

Every check runs inside a container from the `todo-app` image, with a new Docker volume for each scenario, so the results do not depend on Python installed on Windows.

| ID | What was checked | Result |
|----|------------------|--------|
| B1 | docker build -t todo-app . finishes without errors | PASS |
| T1 | pytest inside Docker passes (============================= 164 passed in 4.75s ==============================) | PASS |
| A1 | add prints 1; list shows pending, high, 2026-12-31 and the title | PASS |
| A4 | edit 1 --priority low changes only the priority | PASS |
| A5 | complete 1 marks it completed; a second time says already completed, exit 0 | PASS |
| A7 | complete 99 prints Error: task 99 does not exist, exit 1 | PASS |
| A9 | export, empty the store, import: same task comes back | PASS |
| A2 | add --title= exits 1, says title is required; list prints No tasks. | PASS |
| A3 | add --due 2026-02-30 exits 1 and creates no task | PASS |
| A12 | add without --title exits 2 with a usage message | PASS |
| A6 | list --priority high --sort due shows task 3 and then task 1 | PASS |
| A10 | import of 3 records with 1 bad priority: Imported 2, Rejected 1, reason shown, exit 0 | PASS |
| A11 | list with a non-JSON data file shows an error (exit 1) and leaves the file unchanged | PASS |
| A13 | list --search python shows Study Python and hides Buy bread | PASS |
| D1 | task created in container A is listed by a new container B after A is deleted (volume) | PASS |
| D2 | -e TODO_DATA_FILE=/app/data/custom.json writes custom.json (not tasks.json) | PASS |
| D3 | a file on the Windows host can be imported with -v <folder>:/import | PASS |
| D4 | docker run todo-app with no arguments shows the help (CMD --help) | PASS |
| D5 | docker run returns the app exit codes 0, 1 and 2 to PowerShell ($LASTEXITCODE) | PASS |

B = build, T = tests, A = acceptance examples from `requirements.md`, D = Docker-specific checks.
