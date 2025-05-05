import unittest
from isotonic import fit


class Pooled(unittest.TestCase):
    def test_ties(self):
        f = fit([(1, 1), (1, 1), (2, 0), (3, 1)])
        self.assertEqual([f(x) for x in (-1, 1, 2.1, 3, 7)], [2 / 3] * 3 + [1, 1])

    def test_cascade(self):
        f = fit([(1, 1), (2, 1), (3, 0), (4, 0)])
        self.assertEqual(f(1), 0.5)

    def test_invalid(self):
        self.assertRaises(ValueError, fit, [])
        self.assertRaises(ValueError, fit, [(1, 2)])
