import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import config as c
import materials as mat
import mesh


def volume(p, elems):
    tets = [(0,1,3,4), (1,2,3,6), (1,3,4,6), (3,4,6,7), (1,4,5,6)]
    return sum(abs(np.linalg.det(p[e][list(t[1:])] - p[e][t[0]])) / 6 for e in elems for t in tets)


class Tests(unittest.TestCase):
    def test_jacobians_positive(self):
        for h in (2.0, 1.0):
            for builder in (mesh.target, lambda s: mesh.sphere(s / 2)):
                p, el = builder(h)
                self.assertGreater(min(mesh.det(p[e]) for e in el), 0)

    def test_volumes(self):
        p, el = mesh.sphere(0.5)
        exact = np.pi * c.D**3 / 6 / 4
        self.assertAlmostEqual(volume(p, el) / exact, 1.0, delta=0.05)
        p, el = mesh.target(2.0)
        self.assertAlmostEqual(volume(p, el), (c.BLOCK / 2)**2 * c.BLOCK, delta=1.0)

    def test_hardening_is_monotonic(self):
        for m in mat.MODELS:
            s = [row[0] for row in mat.table(m)]
            self.assertTrue(all(b > a for a, b in zip(s, s[1:])), m)


if __name__ == "__main__":
    unittest.main()
