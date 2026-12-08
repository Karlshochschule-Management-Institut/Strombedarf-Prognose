import pygit2.repository
# import sys
# import yaml


# def consistency_check(dvc_yaml: str, repo: pygit2.Repository):
#     with open(dvc_yaml) as fh:
#         data = yaml.safe_load(fh)
#     files = [f for step in data.values() for f in step]
#     status = repo.status()
#     index = repo.index

#     for f in files:
#         if f not in index:
#             print(f"NOT TRACKED  {f}")
#         elif f in status:
#             print(f"UNCOMMITTED  {f}  ({status[f]:#x})")
#         else:
#             print(f"COMMITTED    {f}")


def get_last_commit():
    # consistency_check("dvc.yaml", ".")
    repo = pygit2.Repository(".")
    return str(repo.head.target)
