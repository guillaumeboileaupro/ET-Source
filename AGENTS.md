# ET-Source - Development guide

## Scope

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

## Ownership and interface boundaries

Own ET source-observation adapters and injections; source physics belongs to GW-Sources, geometry/noise to ET-Instrument, background cosmology to ET-Cosmology.

## Working on this repository

- Keep domain responsibilities and interface contracts explicit.
- Maintain documented units, parameter conventions, error handling and validation fixtures.
- Add tests for changed behavior and boundary conditions.
- For numerical changes, record reference comparisons and tolerances.
- For optimization changes, compare elapsed time, peak memory and numerical agreement.
- Keep dependency releases and contracts compatible with their documented versions.

## Development sequence

1. Select a task and checkpoint in [TODO.md](TODO.md); read its acceptance criteria in [DEV_PLAN.md](DEV_PLAN.md).
2. Define input/output contracts, units, supported domain, failure states and the smallest independent fixture before implementing behavior.
3. Keep optional backends independently installable. Compare scientifically meaningful outputs using an independently justified tolerance; record runtime and peak memory for performance changes.
4. Extend tests for normal, boundary and invalid cases. Distinguish contract fixtures from physical reference results. Update the matching task only when evidence exists.

## Domain priorities

- ETS-02.1: Validate detector-projected waveforms.
- ETS-03.1: Generate matched network injection ensembles.
- ETS-04.1: Develop detection-range and horizon interfaces.
- ETS-04.2: Verify selection across source populations.

## Checks

```bash
python3 scripts/check_specification.py
```

See [requirements](SPECIFICATIONS.md), [architecture](ARCHITECTURE.md) and [validation](docs/VALIDATION.md).
