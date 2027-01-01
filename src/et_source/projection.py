# SPDX-License-Identifier: GPL-3.0-only
"""Single circular binary in the three ET channels, over a short segment.

The source model comes from GW-Sources and the finite-arm response from
ET-Instrument. This module fixes the phase, polarization and sky
conventions between them and records the domain of validity.
"""
from dataclasses import asdict, dataclass
from math import cos, isfinite, pi, sin

from gw_constants import CATALOG_SHA256, C_M_S
from gw_sources.circular_binary import chirp_mass_kg, source_frequency_derivative_hz_s
from gw_sources.frames import CircularBinary, observed_polarization_amplitudes, rotate_polarization
from et_instrument.finite_arm import DETECTOR_CHANNELS, StaticNetworkGeometry, directional_response
from et_instrument.finite_arm_reference import directional_reference
import numpy as np

SCHEMA = "et-source/projection/1"
BACKENDS = ("rust", "reference")
MAX_SAMPLES = 2**20


def propagation_frame(colatitude_rad, azimuth_rad):
    """Right-handed (k, u, v) for a source at the given sky position.

    The source direction is n = (sin a cos b, sin a sin b, cos a) in the
    geometry frame, for colatitude a and azimuth b. The wave travels along
    k = -n. u points to increasing colatitude and v to decreasing azimuth.
    """
    a, b = float(colatitude_rad), float(azimuth_rad)
    if not (isfinite(a) and 0 <= a <= pi and isfinite(b)):
        raise ValueError("colatitude in [0, pi] and a finite azimuth are required")
    k = -np.array([sin(a)*cos(b), sin(a)*sin(b), cos(a)])
    u = np.array([cos(a)*cos(b), cos(a)*sin(b), -sin(a)])
    v = np.array([sin(b), -cos(b), 0.])
    return k, u, v


@dataclass(frozen=True, eq=False)
class Projection:
    """Strain (sample, channel); samples without waveform support are NaN."""
    time_s: np.ndarray
    strain: np.ndarray
    valid: np.ndarray
    channels: tuple[str, ...]
    manifest: dict


def _support(geometry, k):
    """Earliest and latest wave-origin time minus reception time, per channel.

    The argument t_event - k.x/c is linear along each photon segment, so its
    extremes are at the two beam-splitter events and the two end mirrors.
    """
    vertex, ends = geometry.positions_m[:, :1], geometry.positions_m[:, 1:]
    light = np.linalg.norm(ends-vertex, axis=-1)/C_M_S
    at_vertex, at_ends = -(vertex@k)/C_M_S, -(ends@k)/C_M_S
    offsets = np.concatenate((at_vertex, at_vertex-2*light, at_ends-light), axis=1)
    return offsets.min(axis=1), offsets.max(axis=1)


def project_binary(binary, *, geometry, colatitude_rad, azimuth_rad, phase_rad, start_s, cadence_s,
                   samples, waveform_interval_s, backend="rust", workers=1, max_drift_phase_rad=.1):
    """Project a monochromatic circular binary into ET1, ET2, ET3.

    In the principal basis (p, q) of GW-Sources, at the origin of the geometry
    frame, h_plus = A_plus cos(2 pi f t + phase) and h_cross = A_cross
    sin(2 pi f t + phase). p is u rotated right-handedly about k by the
    polarization angle. The waveform exists for origin times inside
    waveform_interval_s; there is no extrapolation or taper.

    Output is the fractional round-trip arm difference, dimensionless, without
    cavity response or instrument calibration. The detector is static: Earth
    rotation is neglected. Segments whose frequency drift changes the phase
    by more than max_drift_phase_rad are rejected.
    """
    if not isinstance(binary, CircularBinary) or not isinstance(geometry, StaticNetworkGeometry):
        raise ValueError("expected a GW-Sources CircularBinary and an ET-Instrument geometry")
    if backend not in BACKENDS:
        raise ValueError("backend must be 'rust' or 'reference'")
    if type(samples) is not int or not 2 <= samples <= MAX_SAMPLES:
        raise ValueError("samples outside [2, 2^20]")
    first, last = (float(x) for x in waveform_interval_s)
    if (not all(isfinite(x) for x in (phase_rad, start_s, cadence_s, first, last, max_drift_phase_rad))
            or cadence_s <= 0 or first >= last or max_drift_phase_rad <= 0):
        raise ValueError("invalid time grid, phase or waveform interval")
    amplitudes = observed_polarization_amplitudes(binary)  # checks frame and distance
    f = binary.gw_frequency_hz
    if f*cadence_s >= .5:
        raise ValueError("signal frequency must be below Nyquist")
    time = start_s+cadence_s*np.arange(samples)
    # The phase is referenced to t = 0, so the largest |t| sets the drift.
    span = float(np.max(np.abs(time[[0, -1]])))
    drift = pi*span**2*source_frequency_derivative_hz_s(
        chirp_mass_kg(binary.mass1_kg, binary.mass2_kg), f)
    if drift > max_drift_phase_rad:
        raise ValueError(f"frequency drift changes the phase by {drift:.3g} rad; shorten the segment")

    k, u, v = propagation_frame(colatitude_rad, azimuth_rad)
    plus, cross = rotate_polarization(amplitudes[0], -1j*amplitudes[1], -binary.polarization_rad)
    respond = {"rust": lambda *a, **o: directional_response(*a, workers=workers, **o),
               "reference": directional_reference}[backend]
    response = respond(geometry, [f], k=k, u=u, v=v, frame_id=geometry.frame_id)[0]
    phasor = response@np.array([plus, cross])*np.exp(1j*phase_rad)
    strain = np.real(phasor*np.exp(2j*pi*f*time)[:, None])
    low, high = _support(geometry, k)
    valid = (time[:, None]+low >= first) & (time[:, None]+high <= last)
    strain[~valid] = np.nan
    manifest = {
        "schema": SCHEMA, "qualification": "numerical fixture", "backend": backend,
        "source": {"family": "circular point-mass binary, leading quadrupole, constant frequency",
                   **asdict(binary)},
        "sky": {"frame_id": geometry.frame_id, "colatitude_rad": float(colatitude_rad),
                "azimuth_rad": float(azimuth_rad), "propagation": k.tolist(),
                "u": u.tolist(), "v": v.tolist()},
        "phase_rad": float(phase_rad), "phase_origin": "geometry frame origin at t = 0",
        "geometry": {"design_id": geometry.design_id, "geometry_sha256": geometry.identity(),
                     "positions_m": geometry.positions_m.tolist()},
        "channels": list(DETECTOR_CHANNELS),
        "observable": "fractional round-trip arm difference",
        "calibration": "none; dimensionless strain response without cavities",
        "sampling": {"start_s": float(start_s), "cadence_s": float(cadence_s), "samples": samples,
                     "waveform_interval_s": [first, last],
                     "valid_samples": valid.sum(axis=0).tolist()},
        "validity": {"neglected_drift_phase_rad": drift, "maximum_drift_phase_rad": float(max_drift_phase_rad),
                     "detector_motion": "neglected"},
        "channel_amplitude": np.abs(phasor).tolist(),
        "constants_sha256": CATALOG_SHA256,
    }
    for a in (time, strain, valid):
        a.setflags(write=False)
    return Projection(time, strain, valid, DETECTOR_CHANNELS, manifest)
