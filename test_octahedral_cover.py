import itertools
import random
import unittest
from fractions import Fraction as Q

from octahedral_cover import certify, verify, Cover, Gap, Leaf, Node


class Tests(unittest.TestCase):
    def test_many_corners(self):
        pts = list(itertools.product((-4,4), repeat=3))
        for threshold in range(1,5):
            cert = certify(pts+pts, threshold, 1)
            self.assertIsInstance(cert, Cover)
            self.assertTrue(verify(pts+pts, threshold, 1, cert))

    def test_exact_gap(self):
        cert = certify([(2,2,2)], 1)
        self.assertIsInstance(cert, Gap)
        self.assertTrue(verify([(2,2,2)], 1, 0, cert))
        self.assertFalse(verify([(2,2,2)], 1, 0, Gap((0,0,2), ())))

    def test_unknown(self):
        pts = [tuple(s if i==j else 0 for i in range(3))
               for s in (-1,1) for j in range(3)]
        self.assertIsNone(certify(pts, Q(1,3), depth=2))
        self.assertFalse(verify(pts, Q(1,3), 0, None))
        cert = certify(pts, Q(1,4), depth=3)
        self.assertIsInstance(cert, Cover)
        self.assertTrue(verify(pts, Q(1,4), 0, cert))

    def test_reject_mutation(self):
        pts = list(itertools.product((-1,1), repeat=3))
        cert = certify(pts, 1)
        self.assertFalse(verify(pts, 1, 0, Cover((Leaf((8,)),)+cert.roots[1:])))
        self.assertFalse(verify(pts, 1, 0, Cover((Node((Leaf((0,)),)*3),)+cert.roots[1:])))
        self.assertFalse(verify(pts, 1, 1, Cover((Leaf((0,0)),)+cert.roots[1:])))

    def test_sample_consistency(self):
        rng = random.Random(285)
        dirs = [
            (Q(a,5), Q(b,5), Q(c,5))
            for a,b,c in itertools.product(range(-5,6), repeat=3)
            if abs(a)+abs(b)+abs(c)==5
        ]
        for trial in range(160):
            pts = [tuple(rng.randrange(-8,9) for _ in range(3))
                   for _ in range(rng.randrange(12))]
            k, t = trial % 3, Q(trial%7-3, 2)
            cert = certify(pts, t, k, depth=1)
            if cert is not None:
                self.assertTrue(verify(pts, t, k, cert))
            if isinstance(cert, Cover):
                for direction in dirs:
                    count = sum(sum(x*y for x,y in zip(v,direction)) >= t for v in pts)
                    self.assertGreater(count,k)

    def test_inputs(self):
        with self.assertRaises(ValueError):
            certify([(0,0,0)], 0.5)
        with self.assertRaises(ValueError):
            certify([(1,1,1)], 1, True)
        with self.assertRaises(ValueError):
            certify([(0,0)], 0)
