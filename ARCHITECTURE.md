# ET-Source - Architecture

## Responsibilities

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

ET source observations, channel data and injection manifests.

## Component boundary

Own ET source-observation adapters and injections; source physics belongs to GW-Sources, geometry/noise to ET-Instrument, background cosmology to ET-Cosmology.

The scientific or technical implementation owns its domain contracts and exposes tested interfaces. Data formats may vary by workload but shared schema versions, units, axes and provenance remain explicit. Native implementations use stable data interfaces and are independently validated. Release dependencies are versioned only when compatible artifacts exist; the initial integration contracts do not imply that dependencies have already been released.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Planned required integration dependency |
| [ET-Instrument](https://github.com/guillaumeboileaupro/ET-Instrument) | Planned required integration dependency |

```mermaid
flowchart TD
  USER[User workflow] --> API[Public or local interface]
  API --> IMPL[ET-Source implementation]
  IMPL --> OUT[ET-Source results and diagnostics]
  IMPL --> DEP0[GW-Core]
  IMPL --> DEP1[GW-Sources]
  IMPL --> DEP2[ET-Instrument]

```

## Execution

Python; optional native kernels. CPU execution is the reference path when applicable. Accelerator and distributed execution are tested independently when implemented. Lightweight fixtures support independent development and avoid unnecessary runtime coupling.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.
