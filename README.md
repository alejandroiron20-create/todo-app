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

## Test
```
docker run --rm --entrypoint pytest todo-app
```
