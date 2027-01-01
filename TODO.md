# ET-Source - Backlog

- [ ] **ETS-01 - Define source projection contracts**: Specify waveform, coordinate, polarization, time and channel conventions.
- [ ] **ETS-02 - Implement source and response composition**: Project source waveforms through documented ET response models with explicit normalization.
- [ ] **ETS-03 - Generate reproducible injection datasets**: Combine validated source and noise configurations with provenance and independently controlled realizations.
- [ ] **ETS-04 - Validate synthetic observations**: Test response limits, channel consistency, numerical agreement and metadata round trips.
- [ ] **ETS-05 - Package adapters and examples**: Deliver independent APIs, CLI, synthetic notebooks and integration tests.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [ ] **ETS-02.1 - Validate detector-projected waveforms**: Test independent detector orientations, network channel mappings, time delays, polarization and response normalization.
- **ETS-02.1 (partial)**: One monochromatic binary is projected through the finite-arm response of the ideal co-located triangle and compared with an independent photon-path integral. Separated networks, other orientations and an external reference remain open. See [notebook interface](docs/NOTEBOOK_INTERFACE.md).
- [ ] **ETS-03.1 - Generate matched network injection ensembles**: Store per-detector strain, independent/correlated noise and injected truth with consistent sampling and manifest seeds.
- [ ] **ETS-04.1 - Develop detection-range and horizon interfaces**: Specify redshift, source/observer mass, waveform termination, SNR integral and sensitivity configuration. Test analytical limits and independent waveform reference comparisons.
- [ ] **ETS-04.2 - Verify selection across source populations**: Distinguish optimal, orientation-averaged and detected populations. Check results under fixed thresholds and changing instrument response.

## Observation and spectral qualification checkpoints

- [ ] First validate a single waveform projected into calibrated strain for each specified detector orientation; verify the long-wavelength colocated triangle cancellation and its domain before adding any environmental noise.
- [ ] Use a checksum-identified ET design curve for a short strain injection ensemble, with explicit sampling, band and noise seeds; no seismometer series can substitute for strain.

## Next integrated scientific milestones (2026-12-29)

- [ ] **ETS-02.2**: After ET-Instrument finite-arm/separated geometry qualification, propagate a single GW-Sources waveform through the three calibrated detectors; compare phase and amplitude with the co-located limit and quantify null-channel leakage over frequency and sky.
- [ ] **ETS-03.2**: Reuse the ET-Cosmology and ET-Instrument observation contracts to combine independent correlated strain noise and resolved waveform injections, with GW-Core provenance and immutable truth labels. Test complex CSD cross-term closure and reference matched-filter SNR with no-injection controls.

## Native-first architecture correction

- [ ] **Native production gate**: Implement ET-specific source projections on the common Rust/GW-Sources contracts; add C++ scientific/GPU adapters only where supported, keeping source populations separate from detector response. Record owned native API, shared data schema, independent scientific parity, Linux build, parallel CPU and bounded-memory measurements. Qualify CUDA/ROCm and distributed execution by workload; do not close this gate on documentation or Python-only tests.
- [ ] **Constants and configuration gate**: Audit all physical literals and consume versioned GW-Constants where applicable; retain explicit configuration, reference fixtures and historical parameter sets; test unit and binary64 parity.
