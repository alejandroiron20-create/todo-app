# Step 4 – Command line interface

*Translated from Spanish. Compiled afterwards.*

## Instruction
Implement only Step 4 on `feature/cli`, with end-to-end tests; run pytest; no commit or merge until approved.

## Agent delivered
`todo/cli.py`, `todo/__main__.py` and `tests/test_cli.py`. Commit `385f3fd`, merge `6a0a0d4`.

## Manual checks (done by us)
```text
PS> $env:TODO_DATA_FILE="$env:TEMP\prueba.json"
PS> python -m todo add --title "Entregar informe" --priority high --due 2026-12-31
1
PS> python -m todo list
ID  STATUS   PRIORITY  DUE         TITLE
1   pending  high      2026-12-31  Entregar informe
PS> python -m todo add --title ""
usage: python -m todo add [-h] --title TITLE [--description DESCRIPTION] [--priority PRIORITY] [--due DUE]
python -m todo add: error: argument --title: expected one argument
PS> python -m todo add --title "todo app"
2
PS> python -m todo complete 99
Error: task 99 does not exist
PS> python -m todo add
usage: python -m todo add [-h] --title TITLE [--description DESCRIPTION] [--priority PRIORITY] [--due DUE]
python -m todo add: error: the following arguments are required: --title
PS> echo $LASTEXITCODE
2
PS> python -m todo add --title=""
Invalid title: title is required
PS> echo $LASTEXITCODE
1
PS> python -m todo list
ID  STATUS   PRIORITY  DUE         TITLE
1   pending  high      2026-12-31  Entregar informe
2   pending  medium    -           todo app
```

## Observation: empty title in PowerShell
`--title ""` returned a usage error because Windows PowerShell drops empty quotes before Python receives them. It is not a bug in the app: `--title=""` gives the expected message and exit code 1.

## Push
The agent's push failed because its quota ran out (see 06). We pushed by hand.
