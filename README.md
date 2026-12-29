# ET-Source

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

## Scope

ET source observations, channel data and injection manifests.

## Development status

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

## Technology

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement ET-specific source projections on the common Rust/GW-Sources contracts; add C++ scientific/GPU adapters only where supported, keeping source populations separate from detector response.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Planned required integration dependency |
| [ET-Instrument](https://github.com/guillaumeboileaupro/ET-Instrument) | Planned required integration dependency |

## Development

```bash
python3 scripts/check_specification.py
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).
