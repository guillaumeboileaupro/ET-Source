# ET-Source

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

## Scope

ET source observations, channel data and injection manifests.

## Development status

`et_source.project_binary` projects one monochromatic circular binary into the three channels of an ideal static triangle, with validity masks and a manifest. It is a numerical fixture. Chirping waveforms, site geometry, noise and physical validation are planned.

## Technology

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement ET-specific source projections on the common Rust/GW-Sources contracts; add C++ scientific/GPU adapters only where supported, keeping source populations separate from detector response.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Required, pinned to a commit in `pyproject.toml` |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Required, pinned to a commit in `pyproject.toml` |
| [ET-Instrument](https://github.com/guillaumeboileaupro/ET-Instrument) | Required, pinned to a commit in `pyproject.toml` |

## Development

```bash
python3 scripts/check_specification.py
python -m pip install -e ".[native]"
python -m unittest discover -s tests -v
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)
- [Notebook interface](docs/NOTEBOOK_INTERFACE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).
