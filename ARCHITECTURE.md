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

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement ET-specific source projections on the common Rust/GW-Sources contracts; add C++ scientific/GPU adapters only where supported, keeping source populations separate from detector response.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.


## Shared physical constants

Consume [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) at a pinned compatible catalog version when physical or detector reference values are needed. Do not introduce local duplicates. Keep explicit model parameters, actual orbits, and historical reproduction fixtures distinct from the universal catalog.
