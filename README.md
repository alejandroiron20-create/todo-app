# To-do list (CLI)

A command-line to-do list written in Python 3.12. Tasks are stored in a JSON file.

## Build
```
docker build -t todo-app .
```

## Run
```
docker run --rm -v todo-data:/app/data todo-app add --title "Hand in report" --priority high --due 2026-12-31
docker run --rm -v todo-data:/app/data todo-app list
```
The volume `todo-data` keeps the tasks after a container is removed.

## Commands
- `add --title T [--description D] [--priority low|medium|high] [--due YYYY-MM-DD]`
- `edit ID [--title T] [--description D] [--priority P] [--due YYYY-MM-DD|none]`
- `complete ID`
- `list [--status pending|completed] [--priority P] [--due-by YYYY-MM-DD] [--search TEXT] [--sort id|priority|due|status]`
- `export PATH`
- `import PATH`

To keep exported files, use a path inside the volume, such as `data/backup.json`.

## Data file (`TODO_DATA_FILE`)
Tasks are saved in `data/tasks.json` (inside the container: `/app/data/tasks.json`). To use another file, set the environment variable `TODO_DATA_FILE`:
```
docker run --rm -e TODO_DATA_FILE=/app/data/work.json -v todo-data:/app/data todo-app list
```
Keep the file inside `/app/data` so that it is stored in the volume.

To import a JSON file that is on your computer, mount its folder (PowerShell example):
```
docker run --rm -v todo-data:/app/data -v "${PWD}:/import" todo-app import /import/tasks.json
```

## Test
```
docker run --rm --entrypoint pytest todo-app
```

To check every acceptance example inside Docker on Windows, open Docker Desktop and run `evidence\verify-docker.bat`. It writes `evidence/10-docker-verification.md` and a full log.

## Without Docker
Requires Python 3.12 or newer.
```
pip install pytest
python -m todo list
pytest
```
Run these commands from the project folder. In PowerShell, use `$env:TODO_DATA_FILE="C:\path\tasks.json"` to change the data file.
