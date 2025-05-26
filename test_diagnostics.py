from calibration.diagnostics import compare, wilson, diagnostic, figure
from calibration.__main__ import labeled
from isotonic import fit, weighted, Curve, Block
from xml.etree import ElementTree
from pathlib import Path
import tempfile, unittest, random


class Curves(unittest.TestCase):
    def test_frequency_weights(self):
        rng = random.Random(44)
        for _ in range(50):
            rows = [
                (rng.randrange(10), rng.randrange(2), rng.randint(1, 8))
                for _ in range(40)
            ]
            self.assertEqual(
                weighted(rows).blocks,
                fit((x, y) for x, y, n in rows for _ in range(n)).blocks,
            )

    def test_roundtrip(self):
        model = weighted([(1, 1, 2), (2, 0, 1), (3, 1, 1)])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "model.json"
            model.save(f)
            loaded = Curve.read(f)
            self.assertEqual(loaded.blocks, model.blocks)
            self.assertTrue(loaded.extrapolates(0))
            self.assertEqual(loaded.block(2).count, 3)

    def test_reject(self):
        for n in (0, -1, 0.1, True):
            with self.assertRaises(ValueError):
                weighted([(0, 1, n)])
        with self.assertRaises(ValueError):
            Curve([Block(1, 2, 2, 2), Block(3, 4, 0, 1)])

    def test_empty(self):
        with self.assertRaises(ValueError):
            diagnostic([])

    def test_wilson(self):
        lo, hi = wilson(0, 10)
        self.assertAlmostEqual(lo, 0)
        self.assertAlmostEqual(hi, 0.27753, 4)

    def test_audit_endpoints(self):
        r = diagnostic([(0, 0, 2), (1, 1, 1)])
        self.assertEqual(r["ece"], 0)
        self.assertEqual([x["bin"] for x in r["points"]], [0, 9])

    def test_holdout(self):
        model = weighted(labeled(Path("examples/tune.csv")))
        out = compare(model, labeled(Path("examples/later.csv")))
        self.assertEqual(out["after"]["n"], 1800)
        self.assertAlmostEqual(out["after"]["brier"], 0.20077165)
        self.assertEqual(
            len(ElementTree.fromstring(figure(out)).findall(".//{*}circle")), 20
        )

    def test_calibration_can_get_worse(self):
        model = fit([(0.1, 0), (0.9, 1)])
        out = compare(model, [(0.05, 1, 1), (0.95, 0, 1)])
        self.assertGreater(out["after"]["brier"], out["before"]["brier"])
        self.assertEqual(out["outside"], 2)


class BinEdges(unittest.TestCase):
    def test_decimal_boundary(self):
        result = diagnostic([(0.57, 0, 1), (0.58, 1, 1)], 50)
        self.assertAlmostEqual(result["ece"], 0.495)
