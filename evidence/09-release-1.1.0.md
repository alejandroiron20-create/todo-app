# Release 1.1.0

Done by hand: `release/1.1.0` merged into `main`, tag `v1.1.0`, `main` merged back into `develop`.

```text
*   b8f5e84 (HEAD -> develop, origin/develop) Merge release 1.1.0 back into develop
|\
| *   3ef0885 (tag: v1.1.0, origin/main, origin/HEAD, main) Release 1.1.0
| |\
| |/
|/|
* | f9839a4 (origin/release/1.1.0, release/1.1.0) Add evidence for release 1.0.0 and search
* |   6929049 Merge branch 'feature/search' into develop
|\ \
| * | d38cb47 (origin/feature/search, feature/search) Add text search to list (R13)
|/ /
* | c080a09 Merge release 1.0.0 back into develop
```

## Docker check of v1.1.0
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /app
configfile: pyproject.toml
testpaths: tests
collected 164 items

tests/test_cli.py ..................                                     [ 10%]
tests/test_models_validation.py ........................................ [ 35%]
...................................................................      [ 76%]
tests/test_service.py .................                                  [ 86%]
tests/test_storage.py ......................                             [100%]

============================= 164 passed in 2.70s ==============================