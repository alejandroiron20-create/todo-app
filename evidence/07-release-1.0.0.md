# Release 1.0.0

Done by hand (agent quota exhausted): `release/1.0.0` merged into `main`, tag `v1.0.0`, `main` merged back into `develop`. The log below is partial.

```text
PS C:\Users\user\Documents\GitHub\todo-app> git log --oneline --graph --all
*   c080a09 (HEAD -> develop, origin/develop) Merge release 1.0.0 back into develop
|\  
| *   7a336cd (tag: v1.0.0, origin/main, origin/HEAD, main) Release 1.0.0
| |\  
| |/  
|/|   
* | 1f6033a (origin/release/1.0.0, release/1.0.0) Add evidence for Docker and quota limit
* |   21fb302 Merge branch 'feature/docker' into develop
|\ \  
| * | 99cb850 (origin/feature/docker, feature/docker) Add Dockerfile and README (Step 5)
|/ /  
* |   6a0a0d4 Merge branch 'feature/cli' into develop
|\ \  
| * | 385f3fd (origin/feature/cli, feature/cli) Implement CLI entry point and end-to-end tests (Step 4)
|/ /  
* |   e98668f Merge branch 'feature/service' into develop
|\ \  
| * | 1d8f165 (origin/feature/service, feature/service) Implement task service, filtering, and sorting (Step 3)
|/ /  
* | d509684 Update evidence
* |   7b23922 Merge branch 'feature/storage' into develop
|\ \  
| * | 47a2933 (origin/feature/storage, feature/storage) Implement JSON storage, export, and partial import (Step 2)
|/ /  
* | 0b87fff Update evidence
* |   c40ffdf Merge branch 'feature/models-validation' into develop
|\ \  
| * | f59fae9 (origin/feature/models-validation, feature/models-validation) Implement domain models and valida:
```
