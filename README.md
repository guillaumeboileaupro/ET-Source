# ET-Source

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

## Scope

ET source observations, channel data and injection manifests.

## Development status

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

## Technology

Python; optional native kernels. Linux is the target platform. Software releases are distributed through GitHub Releases and applicable Python and Conda package channels.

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
