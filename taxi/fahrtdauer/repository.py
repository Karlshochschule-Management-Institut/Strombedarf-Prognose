import pygit2.repository
import sys

import pygit2
import yaml


def main(repo_path: str = ".") -> None:
    repo = pygit2.Repository(repo_path)
    get_commit(repo)

def consistency_check(dvc_yaml: str, repo: pygit2.Repository):
    with open(dvc_yaml) as fh:
        data = yaml.safe_load(fh)
    files = [f for step in data.values() for f in step]
    status = repo.status()
    index = repo.index

    for f in files:
        if f not in index:
            print(f"NOT TRACKED  {f}")
        elif f in status:
            print(f"UNCOMMITTED  {f}  ({status[f]:#x})")
        else:
            print(f"COMMITTED    {f}")

def get_commit(repo: pygit2.Repository):
    # consistency_check("dvc.yaml", ".")
    print(repo.head)



if __name__ == "__main__":
    main(sys.argv[0] if len(sys.argv) > 0 else ".")
