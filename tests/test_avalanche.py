import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from measure import avalanche


class TestAvalanche(unittest.TestCase):

    def test_returns_right_number_of_trials(self):
        counts = avalanche(trials=500, msglen=16, seed=1)
        self.assertEqual(len(counts), 500)

    def test_counts_in_valid_range(self):
        # cada recuento está entre 0 y 256 bits
        counts = avalanche(trials=500, msglen=16, seed=1)
        for c in counts:
            self.assertGreaterEqual(c, 0)
            self.assertLessEqual(c, 256)

    def test_mean_near_128(self):
        # la media debe acercarse a 128 (margen generoso)
        counts = avalanche(trials=1000, msglen=32, seed=42)
        media = sum(counts) / len(counts)
        self.assertTrue(120 <= media <= 136, f"media fuera de rango: {media}")

    def test_reproducible(self):
        # misma semilla -> mismos resultados
        a = avalanche(trials=100, msglen=16, seed=7)
        b = avalanche(trials=100, msglen=16, seed=7)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()