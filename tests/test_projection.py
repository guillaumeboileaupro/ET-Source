# SPDX-License-Identifier: GPL-3.0-only
import contextlib
from dataclasses import replace
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
from et_instrument.finite_arm import historical_triangle

from et_source import project_binary, projection, propagation_frame
from et_source.projection_evidence import _sources, build, main, write

NATIVE = importlib.util.find_spec("et_instrument_rust_native") is not None
BACKEND = "rust" if NATIVE else "reference"


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        _, self.binary, self.sky = next(_sources(1))
        self.options = {"geometry": historical_triangle(), "start_s": 0., "cadence_s": 1/1024,
                        "samples": 128, "waveform_interval_s": (-1., 1.), "backend": BACKEND}

    def project(self, binary=None, **changes):
        return project_binary(binary or self.binary, **{**self.sky, **self.options, **changes})

    def test_native_backend_is_present_when_required(self):
        if os.environ.get("ET_REQUIRE_RUST") == "1":
            self.assertTrue(NATIVE)

    def test_propagation_frame(self):
        for a, b in ((0., 0.), (1.1, 4.), (np.pi, 2.)):
            k, u, v = propagation_frame(a, b)
            np.testing.assert_allclose(np.cross(u, v), k, atol=1e-15)
            np.testing.assert_allclose(np.stack((k, u, v))@np.stack((k, u, v)).T, np.eye(3), atol=1e-15)

    def test_face_on_polarization_is_a_phase(self):
        # cos(x) e_plus + sin(x) e_cross is e_plus turned by x/2 about k, so
        # turning the basis by a equals adding 2a to the phase.
        face_on = replace(self.binary, inclination_rad=0., polarization_rad=0.)
        turned = replace(face_on, polarization_rad=.3)
        np.testing.assert_allclose(self.project(turned).strain,
                                   self.project(face_on, phase_rad=self.sky["phase_rad"]+.6).strain,
                                   rtol=0, atol=1e-12*np.abs(self.project(face_on).strain).max())

    def test_support_mask_and_immutability(self):
        result = self.project(waveform_interval_s=(0., .05))
        self.assertTrue(0 < result.valid.sum() < result.valid.size)
        np.testing.assert_array_equal(np.isnan(result.strain), ~result.valid)
        self.assertEqual(result.manifest["sampling"]["valid_samples"], result.valid.sum(axis=0).tolist())
        json.dumps(result.manifest, allow_nan=False)
        with self.assertRaises(ValueError):
            result.strain[0] = 0

    def test_invalid_requests(self):
        for changes in ({"samples": 1}, {"cadence_s": .1}, {"backend": "auto"}, {"colatitude_rad": 4.},
                        {"waveform_interval_s": (1., 0.)}, {"start_s": 1000.}, {"geometry": None}):
            with self.subTest(changes), self.assertRaises(ValueError):
                self.project(**changes)
        with self.assertRaises(ValueError):
            self.project(self.binary.to_frame("source"))
        with self.assertRaises(ValueError):
            self.project(self.binary.to_distance("angular_diameter"))

    def test_missing_rust_is_an_error(self):
        with mock.patch.dict("sys.modules", {"et_instrument_rust_native": None}):
            with self.assertRaises(RuntimeError):
                self.project(backend="rust")


class EvidenceTests(unittest.TestCase):
    def test_command_files_and_determinism(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"a"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(main([str(out), "--backend", BACKEND]), 0)
            evidence = json.loads((out/"evidence.json").read_text())
            self.assertEqual(json.loads(stdout.getvalue()), evidence)
            for name, digest in evidence["files_sha256"].items():
                self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
            self.assertEqual(write(Path(root)/"b", backend=BACKEND), evidence)
            with np.load(out/"projections.npz") as data:
                self.assertEqual(data["strain"].shape, (3, 1024, 3))
            with self.assertRaises(FileExistsError):
                write(out, backend=BACKEND)
        for seed in range(5):
            self.assertTrue(build(seed, BACKEND)[2]["passed"])

    def test_wrong_conventions_are_reported(self):
        rotate, respond = projection.rotate_polarization, projection.directional_reference
        wrong = {
            "polarization sign": ("rotate_polarization", lambda p, c, a: rotate(p, c, -a)),
            "cross sign": ("rotate_polarization", lambda p, c, a: rotate(p, -c, a)),
            "propagation sign": ("directional_reference", lambda *a, **o: respond(*a, **o).conj()),
        }
        for name, (target, function) in wrong.items():
            with self.subTest(name), mock.patch.object(projection, target, function):
                checks = build(backend="reference")[2]["checks"]
                self.assertFalse(checks["path_integral_relative_error"]["passed"])


if __name__ == "__main__":
    unittest.main()
