# Notebook interface

This page lists the ET-Source interfaces that scientific notebooks can use, the evidence available for them and what remains unqualified. Notebooks call these functions; they do not reimplement them.

## Installation

ET-Source has no published release. Pin a full commit SHA and record it with the notebook output:

```bash
python -m pip install "et-source[native] @ git+https://github.com/guillaumeboileaupro/ET-Source.git@<commit>"
```

Python 3.10 or later is required. `pyproject.toml` pins GW-Sources, ET-Instrument, GW-Core and GW-Constants to commits. The `native` extra builds the Rust response of ET-Instrument and needs a Rust toolchain. Without it, only `--backend reference` works; there is no silent fallback.

## Reproducible evidence

```bash
python -m et_source.projection_evidence results/et-source --seed 20270101
```

The command creates a new directory, prints the evidence and exits with status 1 if a check fails. It needs no network and about one second.

| File | Content |
| --- | --- |
| `projections.npz` | `time_s`; `strain` and `valid` with shape (source, sample, channel); `path_integral_strain`, the independent result |
| `manifest.json` | For each source: parameters with frames and units, sky position and polarization vectors, geometry with SHA-256 identity, channels, calibration, sampling, valid samples and validity limits; schema `et-source/projection-set/1` |
| `evidence.json` | Configuration, seed, package versions, check values with limits, null-channel measurements, file digests; schema `et-source/projection-evidence/1` |

| Check | Limit | Meaning |
| --- | --- | --- |
| Path integral | 1e-11 relative | The strain equals a time-domain integral of the wave along both photon round trips, with separately written amplitudes and polarization tensors |
| Support mismatches | 0 | The valid samples are those whose photon events all lie inside the waveform interval |
| Backend | 1e-12 relative | Rust and Python responses agree |
| Long wavelength | 1 (fraction of bound) | The difference from static detector tensors stays below the delay bound 2 pi f (3 L/c) |
| Null channel | 1 (fraction of bound) | The sum of the three channels stays below the same bound |

Repeated runs in the same environment give identical files. Other library or CPU versions can change the last digits, so compare values with tolerances and digests only within one environment.

## Supported interfaces

| Interface | Input | Output |
| --- | --- | --- |
| `et_source.project_binary` | GW-Sources `CircularBinary` in the observer frame with luminosity distance, ET-Instrument geometry, sky angles, phase, time grid, waveform interval, backend | `Projection`: `time_s`, `strain`, `valid`, `channels`, `manifest` |
| `et_source.propagation_frame` | Colatitude and azimuth of the source in rad | Propagation vector k and polarization vectors u, v |

Conventions: channels are ordered `ET1, ET2, ET3`. The strain is the fractional round-trip difference between the first and the second arm. It is dimensionless and includes no cavity or calibration. The source direction is (sin a cos b, sin a sin b, cos a) in the geometry frame for colatitude a and azimuth b, and k points away from the source. In the principal basis, h_plus = A_plus cos(2 pi f t + phase) and h_cross = A_cross sin(2 pi f t + phase) at the frame origin. The polarization angle turns u towards v about k. Samples without waveform support are NaN and marked in `valid`.

**Validity.** The model is one leading-order quadrupole harmonic with constant frequency. `project_binary` rejects a segment if the neglected frequency drift changes the phase by more than 0.1 rad. The geometry is the historical ideal 10 km triangle, static in its own local frame. Earth rotation, site coordinates and sky coordinates such as right ascension are not included.

## Qualification status and blockers

The evidence level is **numerical fixture**. The three binaries are illustrative parameter sets, not catalogue events, and the signals contain no noise. All content is generated under GPL-3.0-only; no external data are used.

| Open item | Consequence for notebooks |
| --- | --- |
| ETS-02.1, detector-projected waveforms | No separated network, site geometry or comparison with an external response code |
| SRC-02 in GW-Sources, waveform families | No chirp, merger, ringdown, spin or tides |
| ETS-03.1, injection ensembles | No noise and no injected data set; combine with ET-Instrument noise explicitly |
| ETS-04.1, range and horizon | No signal-to-noise ratio or detection statement |
| Native production gate | The response is native; the composition in this package is Python |
