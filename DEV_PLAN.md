# ET-Source - Development plan

## 1. ETS-01 - Define source projection contracts

Specify waveform, coordinate, polarization, time and channel conventions.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 2. ETS-02 - Implement source and response composition

Project source waveforms through documented ET response models with explicit normalization.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 3. ETS-03 - Generate reproducible injection datasets

Combine validated source and noise configurations with provenance and independently controlled realizations.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 4. ETS-04 - Validate synthetic observations

Test response limits, channel consistency, numerical agreement and metadata round trips.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 5. ETS-05 - Package adapters and examples

Deliver independent APIs, CLI, synthetic notebooks and integration tests.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## Release sequence

1. Qualify the initial interface and independent synthetic fixtures.
2. Implement the domain-specific functionality and compare against documented references.
3. Integrate compatible dependency releases with contract tests.
4. Qualify Linux distribution artifacts and document limitations.

## Implementation sequence and acceptance

Own ET source-observation adapters and injections; source physics belongs to GW-Sources, geometry/noise to ET-Instrument, background cosmology to ET-Cosmology.

Start with contracts and independently runnable synthetic fixtures. Implement model families in isolation; integrate only compatible interfaces. Run scientific reference comparisons separately from software checks.

| Checkpoint | Parent | Work | Acceptance evidence |
| --- | --- | --- | --- |
| ETS-02.1 | ETS-02 | Validate detector-projected waveforms | Test independent detector orientations, network channel mappings, time delays, polarization and response normalization. |
| ETS-03.1 | ETS-03 | Generate matched network injection ensembles | Store per-detector strain, independent/correlated noise and injected truth with consistent sampling and manifest seeds. |
| ETS-04.1 | ETS-04 | Develop detection-range and horizon interfaces | Specify redshift, source/observer mass, waveform termination, SNR integral and sensitivity configuration. Test analytical limits and independent waveform reference comparisons. |
| ETS-04.2 | ETS-04 | Verify selection across source populations | Distinguish optimal, orientation-averaged and detected populations. Check results under fixed thresholds and changing instrument response. |

Record the exact test command, input/model versions, expected quantities and tolerance rationale in the validation documentation. Mark a checkpoint complete only when its required evidence exists.

## Native production gate

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement ET-specific source projections on the common Rust/GW-Sources contracts; add C++ scientific/GPU adapters only where supported, keeping source populations separate from detector response.

1. Inventory validated reference kernels and boundary contracts.
2. Implement independent Rust production libraries and C++ scientific/GPU kernels by demonstrated need; expose safe PyO3/pybind11 adapters.
3. Compare against Python/reference physics using versioned constants, data, seeds and tolerances.
4. Measure parallel scaling, memory, deterministic CPU behavior and supported GPU/HPC execution through GW-Compute; preserve Linux-only qualification.

Python-only implementation is not production completion.
