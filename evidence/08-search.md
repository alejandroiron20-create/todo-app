# Text search (R13)

Written by hand with Claude's help, because the agent's quota ran out. Branch `feature/search`, commit `d38cb47`.

`list --search TEXT` searches title and description, ignoring case, and combines with the other filters. 164 tests passed on Windows (Python 3.13).

```text
OK: todo/service.py, todo/cli.py, todo/validation.py, tests/test_cli.py, requirements.md, README.md
============================================ test session starts ============================================
platform win32 -- Python 3.13.17, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\user\Documents\GitHub\todo-app
configfile: pyproject.toml
testpaths: tests
collected 164 items                                                                                          

tests\test_cli.py ..................                                                                   [ 10%]
tests\test_models_validation.py ...................................................................... [ 53%]
.....................................                                                                  [ 76%]
tests\test_service.py .................                                                                [ 86%]
tests\test_storage.py ......................                                                           [100%]

============================================ 164 passed in 6.23s ============================================
On branch feature/search
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
        modified:   README.md
        modified:   requirements.md
        modified:   tests/test_cli.py
        modified:   todo/cli.py
        modified:   todo/service.py
        modified:   todo/validation.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        evidence/07-release.md

no changes added to commit (use "git add" and/or "git commit -a")
```
