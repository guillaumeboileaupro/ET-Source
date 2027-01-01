# Dependency contracts

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Required, pinned to a commit in `pyproject.toml` |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Required, pinned to a commit in `pyproject.toml` |
| [ET-Instrument](https://github.com/guillaumeboileaupro/ET-Instrument) | Required, pinned to a commit in `pyproject.toml` |

Each integration records the compatible release and shared schema version in its manifest. Package dependency constraints are added only after the referenced artifacts and their interfaces are available. Optional GPU, scheduler, model and framework adapters do not prevent basic independent installation.
