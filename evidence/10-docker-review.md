# Phase 4 - Docker and verification (Jorge)

Branch: `feature/docker-verification`. I used Claude to help me prepare the check script.

## Who did the Docker part
The agent did not write the Dockerfile or the README because its quota ran out (see `06-quota-limit.md`). They were written by hand (`05-docker.md`).

## What the Dockerfile does
- `FROM python:3.12-slim`: small image with Python 3.12, the version we use.
- `WORKDIR /app`: the app runs in `/app`, so the tasks are saved in `/app/data/tasks.json`. That is why the volume is mounted on `/app/data`.
- `RUN pip install pytest==9.2.0`: so we can run the tests inside Docker.
- `COPY ...`: copies the code and the tests.
- `ENTRYPOINT ["python", "-m", "todo"]`: every container runs the app, for example `docker run todo-app list`.
- `CMD ["--help"]`: with no arguments it shows the help.

`.dockerignore` leaves out `.git`, `evidence` and `data`, so our local tasks are not copied into the image.

## Problem 1: the README was missing things
- The requirements (section 7) say the README must explain installation, how to use it, how to run `pytest` and how to use `TODO_DATA_FILE` in Docker.
- The README only had the Docker commands. `TODO_DATA_FILE` was not mentioned anywhere.
- Probable cause: this step was done by hand and quickly, after the agent stopped working.
- Fix: I added two sections to the README: "Data file (`TODO_DATA_FILE`)" and "Without Docker".
- Check: the script tests the new commands (checks D2 and D3).

## Problem 2: the acceptance examples were not tested in Docker
- Before, in Docker we only ran `pytest`, one `add` and one `list`. We also used `--rm`, so it was not clear that the data survives when a container is deleted.
- Fix: `verify-docker.bat` runs everything inside Docker: build, tests, the acceptance examples A1-A13, and the persistence test (I create a task in one container, delete it with `docker rm`, and a new container still sees the task).
- In PowerShell `--title ""` loses the quotes (see `04-cli.md`), so for A2 I used `--title=`.

## Result
In the first run the script itself had a bug: the A13 check crashed because PowerShell turns a list with only one row into a plain text, so A13 was missing from the summary (18 checks instead of 19). I fixed the script and ran it again.

The results are in `10-docker-verification.md` and the full output is in `10-docker-verification-log.txt`.
