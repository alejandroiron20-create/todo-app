# Step 5 – Docker and README

Dockerfile, .dockerignore and README.md were written by hand with Claude's help, because the agent's quota ran out.

Result: image built, 163 tests passed on Python 3.12, and a task persisted between two different containers.

```text
PS C:\Users\user\Documents\GitHub\todo-app> docker build -t todo-app .
[+] Building 15.9s (12/12) FINISHED                                                      docker:desktop-linux
 => [internal] load build definition from Dockerfile                                                     0.0s
 => => transferring dockerfile: 230B                                                                     0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                                      1.6s
 => [auth] library/python:pull token for registry-1.docker.io                                            0.0s
 => [internal] load .dockerignore                                                                        0.0s
 => => transferring context: 95B                                                                         0.0s
 => [1/6] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee  9.2s
 => => resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee  0.0s
 => => sha256:e3e428093f5e80791498526d73a46eabf0e69575dc10897cf47aa99120e41712 12.12MB / 12.12MB         3.1s
 => => sha256:286d8c291daa64125703b22c3d009462bcae0b630eaa16ad5b934502c4917233 248B / 248B               0.5s
 => => sha256:30cf67d7101c07c55eef20970bc403fbde5f8600c2c4c38b4881a2da4fffb0b6 1.29MB / 1.29MB           3.8s
 => => sha256:40748add9f4f6f944f334cbfc286590d6e93f60fb06f6ee7ffa1b894080ad861 29.84MB / 29.84MB         7.9s
 => => extracting sha256:40748add9f4f6f944f334cbfc286590d6e93f60fb06f6ee7ffa1b894080ad861                0.7s
 => => extracting sha256:30cf67d7101c07c55eef20970bc403fbde5f8600c2c4c38b4881a2da4fffb0b6                0.1s
 => => extracting sha256:e3e428093f5e80791498526d73a46eabf0e69575dc10897cf47aa99120e41712                0.4s
 => => extracting sha256:286d8c291daa64125703b22c3d009462bcae0b630eaa16ad5b934502c4917233                0.0s
 => [internal] load build context                                                                        0.1s
 => => transferring context: 72.91kB                                                                     0.0s
 => [2/6] WORKDIR /app                                                                                   0.2s
 => [3/6] RUN pip install --no-cache-dir pytest==9.2.0                                                   3.4s
 => [4/6] COPY pyproject.toml ./                                                                         0.0s 
 => [5/6] COPY todo ./todo                                                                               0.0s 
 => [6/6] COPY tests ./tests                                                                             0.0s 
 => exporting to image                                                                                   1.2s 
 => => exporting layers                                                                                  0.7s 
 => => exporting manifest sha256:ee59dc423326f8a2b5379227388cbdabbe0b579ac72adc16b741179ad4fded43        0.0s 
 => => exporting config sha256:9c628f55736a17f9f3a1939727a3017e8998d472f8f8479217482593c4a0dee0          0.0s
 => => exporting attestation manifest sha256:53d6c38612b45c8e4c5e9339d103c5ed78cda0df67fedbd760c9ce3951  0.0s
 => => exporting manifest list sha256:bd88f981b3efea367c7614b5da9dcf4593edc0e0bdb9cbd5638fb4760900c725   0.0s
 => => naming to docker.io/library/todo-app:latest                                                       0.0s
 => => unpacking to docker.io/library/todo-app:latest                                                    0.4s
PS C:\Users\user\Documents\GitHub\todo-app> docker run --rm --entrypoint pytest todo-app
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /app
configfile: pyproject.toml
testpaths: tests
collected 163 items

tests/test_cli.py .................                                      [ 10%]
tests/test_models_validation.py ........................................ [ 34%]
...................................................................      [ 76%]
tests/test_service.py .................                                  [ 86%]
tests/test_storage.py ......................                             [100%]

============================= 163 passed in 2.30s ==============================
PS C:\Users\user\Documents\GitHub\todo-app> docker run --rm -v todo-data:/app/data todo-app add --title "Prueba Docker"
1
PS C:\Users\user\Documents\GitHub\todo-app> docker run --rm -v todo-data:/app/data todo-app list
ID  STATUS   PRIORITY  DUE  TITLE
1   pending  medium    -    Prueba Docker
```
