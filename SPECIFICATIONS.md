# ET-Source - Requirements

## Purpose

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

## Deliverables

ET source observations, channel data and injection manifests.

## Functional requirements

### ETS-01 - Define source projection contracts

Specify waveform, coordinate, polarization, time and channel conventions.

### ETS-02 - Implement source and response composition

Project source waveforms through documented ET response models with explicit normalization.

### ETS-03 - Generate reproducible injection datasets

Combine validated source and noise configurations with provenance and independently controlled realizations.

### ETS-04 - Validate synthetic observations

Test response limits, channel consistency, numerical agreement and metadata round trips.

### ETS-05 - Package adapters and examples

Deliver independent APIs, CLI, synthetic notebooks and integration tests.

## Quality requirements

- Inputs, units, conventions and supported parameter domains are documented.
- Invalid inputs fail explicitly rather than producing ambiguous results.
- Public interfaces, configuration schemas and release compatibility are tested.
- Numerical claims require reproducible reference calculations and documented tolerances.
- Performance evidence includes elapsed time, memory use, data size and numerical agreement.
- Linux releases include installation and direct-use examples.

## Operational acceptance

The [implementation sequence](DEV_PLAN.md#implementation-sequence-and-acceptance) defines concrete, independently testable checkpoints for the functional requirements. The [backlog](TODO.md#implementation-checkpoints) tracks the corresponding implementation status.
