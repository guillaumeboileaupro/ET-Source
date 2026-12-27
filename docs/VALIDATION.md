# Validation

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- ETS-01: Specify waveform, coordinate, polarization, time and channel conventions.
- ETS-02: Project source waveforms through documented ET response models with explicit normalization.
- ETS-03: Combine validated source and noise configurations with provenance and independently controlled realizations.
- ETS-04: Test response limits, channel consistency, numerical agreement and metadata round trips.
- ETS-05: Deliver independent APIs, CLI, synthetic notebooks and integration tests.

Scientific results and performance targets are not established by documentation or contract tests alone.
