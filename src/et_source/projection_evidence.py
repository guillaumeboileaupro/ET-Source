# SPDX-License-Identifier: GPL-3.0-only
"""Example ET projections with machine-readable evidence.

    python -m et_source.projection_evidence OUTPUT_DIRECTORY [--seed SEED] [--backend rust]

Three illustrative binaries at random sky positions are projected and
compared with a time-domain integral along the photon paths.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
import platform

import numpy as np
from et_instrument.finite_arm import historical_triangle
from et_instrument.geometry import triangle_tensors
from gw_sources.frames import CircularBinary

from .projection import BACKENDS, project_binary, propagation_frame

SCHEMA = "et-source/projection-evidence/1"
# Entered separately from GW-Constants (exact, CODATA 2018, IAU 2015).
C, G, SUN, MPC = 299792458., 6.67430e-11, 1.3271244e20/6.67430e-11, 3.0856775814913673e22
START, CADENCE, SAMPLES, INTERVAL = -.25, 1/2048, 1024, (-.2, .2)
# name, source-frame masses [Msun], observed GW frequency [Hz], redshift, D_L [Mpc]
SOURCES = (("neutron_star_binary", 1.4, 1.3, 20., .01, 45.),
           ("neutron_star_black_hole", 10., 1.4, 10., .05, 230.),
           ("black_hole_binary", 35., 30., 5., .1, 475.))


def _sources(seed):
    rng = np.random.default_rng(seed)
    for name, m1, m2, f, z, distance in SOURCES:
        binary = CircularBinary(m1*SUN, m2*SUN, "source", f, "observer", z, distance*MPC, "luminosity",
                                float(np.arccos(rng.uniform(-1, 1))), float(rng.uniform(0, pi))
                                ).to_frame("observer")
        yield name, binary, {"colatitude_rad": float(np.arccos(rng.uniform(-1, 1))),
                             "azimuth_rad": float(rng.uniform(0, 2*pi)),
                             "phase_rad": float(rng.uniform(0, 2*pi))}


def _wave(binary, sky):
    """Direct h_ab(T) = A_plus cos(..) (pp-qq) + A_cross sin(..) (pq+qp), and k."""
    a, b, psi = sky["colatitude_rad"], sky["azimuth_rad"], binary.polarization_rad
    n = np.array([sin(a)*cos(b), sin(a)*sin(b), cos(a)])
    u = np.array([cos(a)*cos(b), cos(a)*sin(b), -sin(a)])
    v = np.cross(-n, u)
    p, q = u*cos(psi)+v*sin(psi), v*cos(psi)-u*sin(psi)
    m1, m2, f = binary.mass1_kg, binary.mass2_kg, binary.gw_frequency_hz
    chirp = (m1*m2)**.6/(m1+m2)**.2
    h0 = 4*(G*chirp/C**2)**(5/3)*(pi*f/C)**(2/3)/binary.distance_m
    ci = cos(binary.inclination_rad)
    plus, cross = h0*(1+ci**2)/2*(np.outer(p, p)-np.outer(q, q)), h0*ci*(np.outer(p, q)+np.outer(q, p))

    def strain(origin_time):
        angle = 2*pi*f*origin_time+sky["phase_rad"]
        return np.cos(angle)[..., None, None]*plus+np.sin(angle)[..., None, None]*cross
    return strain, -n


def path_integral(binary, sky, geometry, time, nodes=16):
    """Average h_ab n_a n_b/2 over the events of both round trips.

    Return strain and, from the same events, the waveform support mask.
    """
    strain, k = _wave(binary, sky)
    s, w = np.polynomial.legendre.leggauss(nodes)
    s, w = np.concatenate(([0.], (s+1)/2, [1.])), np.concatenate(([0.], w/2, [0.]))
    out, valid = np.zeros((len(time), 3)), np.ones((len(time), 3), dtype=bool)
    for i, (vertex, positive, negative) in enumerate(geometry.positions_m):
        for end, sign in ((positive, 1), (negative, -1)):
            length = np.linalg.norm(end-vertex)
            n = (end-vertex)/length
            at = vertex+s[:, None]*(end-vertex)
            for event in (time[:, None]-length/C*(2-s), time[:, None]-length/C*s):
                origin = event-at@k/C
                out[:, i] += sign/4*(np.einsum("tsab,a,b->ts", strain(origin), n, n)@w)
                valid[:, i] &= ((origin >= INTERVAL[0]) & (origin <= INTERVAL[1])).all(axis=1)
    return out, valid


def build(seed=20270101, backend="rust"):
    """Return (arrays, manifests, evidence dictionary)."""
    geometry = historical_triangle()
    options = {"geometry": geometry, "start_s": START, "cadence_s": CADENCE, "samples": SAMPLES,
               "waveform_interval_s": INTERVAL}
    light = np.linalg.norm(geometry.positions_m[0, 1]-geometry.positions_m[0, 0])/C
    records, direct, manifests = [], [], {}
    errors = {"path_integral_relative_error": [], "support_mismatches": [], "backend_relative_error": [],
              "long_wavelength_error_over_bound": [], "null_over_bound": []}
    nulls = {}
    for name, binary, sky in _sources(seed):
        result = project_binary(binary, backend=backend, **sky, **options)
        oracle, support = path_integral(binary, sky, geometry, result.time_s)
        scale = np.max(np.abs(oracle))
        valid = result.valid
        errors["path_integral_relative_error"].append(
            np.max(np.abs(result.strain[valid]-oracle[valid]))/scale)
        errors["support_mismatches"].append(int(np.sum(valid != support)))
        if backend == "rust":
            other = project_binary(binary, backend="reference", **sky, **options)
            errors["backend_relative_error"].append(
                np.max(np.abs(result.strain[valid]-other.strain[valid]))/scale)
        # Static tensors at the frame origin. Every photon event differs from
        # (t, origin) by at most 2 L/c + L/(sqrt(3) c) < 3 L/c, and the
        # single-channel response to h_ab cannot exceed its amplitude norm.
        wave, _ = _wave(binary, sky)
        h = wave(result.time_s)
        static = np.einsum("iab,tab->ti", np.array(triangle_tensors()), h)
        quadrature = wave(result.time_s+1/(4*binary.gw_frequency_hz))
        norm = np.sqrt(np.sum(h**2+quadrature**2, axis=(1, 2))/2).max()
        bound = 2*pi*binary.gw_frequency_hz*3*light*norm
        errors["long_wavelength_error_over_bound"].append(
            np.max(np.abs((result.strain-static)[valid]))/bound)
        rows = valid.all(axis=1)
        null = np.abs(result.strain[rows].sum(axis=1)/sqrt(3)).max()
        errors["null_over_bound"].append(null/(sqrt(3)*bound))
        nulls[name] = {"null_to_largest_channel": float(null/scale)}
        manifests[name] = result.manifest
        records.append(result.strain)
        direct.append(np.where(support, oracle, np.nan))
    limits = {"path_integral_relative_error": 1e-11, "support_mismatches": 0,
              "backend_relative_error": 1e-12, "long_wavelength_error_over_bound": 1.,
              "null_over_bound": 1.}
    checks = {name: {"value": float(max(values)), "limit": limits[name],
                     "passed": bool(max(values) <= limits[name])}
              for name, values in errors.items() if values}
    arrays = {"time_s": result.time_s, "strain": np.array(records), "valid": ~np.isnan(np.array(records)),
              "path_integral_strain": np.array(direct)}
    configuration = {"seed": seed, "backend": backend, "start_s": START, "cadence_s": CADENCE,
                     "samples": SAMPLES, "waveform_interval_s": INTERVAL, "sources": SOURCES}

    def installed(name):
        try:
            return version(name)
        except PackageNotFoundError:
            return None
    evidence = {
        "schema": SCHEMA, "qualification": "numerical fixture", "configuration": configuration,
        "configuration_sha256": hashlib.sha256(json.dumps(configuration, sort_keys=True).encode()).hexdigest(),
        "environment": {"python": platform.python_version(), "machine": platform.machine(),
                        **{n: installed(n) for n in ("numpy", "et-source", "gw-sources", "et-instrument",
                                                     "et-instrument-rust-native", "gw-core", "gw-constants")}},
        "checks": checks, "measurements": nulls,
        "passed": all(c["passed"] for c in checks.values()),
    }
    return arrays, manifests, evidence


def write(directory, seed=20270101, backend="rust"):
    """Write into a new directory; an existing one is never modified."""
    arrays, manifests, evidence = build(seed, backend)
    directory = Path(directory)
    directory.mkdir(parents=True)
    np.savez(directory/"projections.npz", **arrays)
    sources = [name for name, *_ in SOURCES]
    (directory/"manifest.json").write_text(json.dumps(
        {"schema": "et-source/projection-set/1", "data": "projections.npz",
         "axes": {"strain": ["source", "sample", "channel"]}, "sources": sources,
         "projections": manifests}, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="ascii")
    evidence["files_sha256"] = {name: hashlib.sha256((directory/name).read_bytes()).hexdigest()
                                for name in ("manifest.json", "projections.npz")}
    text = json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False)+"\n"
    (directory/"evidence.json").write_text(text, encoding="ascii")
    return json.loads(text)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--backend", choices=BACKENDS, default="rust")
    args = parser.parse_args(argv)
    evidence = write(args.directory, args.seed, args.backend)
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
