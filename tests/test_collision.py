import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from measure import truncate, find_collision
from sha256 import sha256


class TestCollision(unittest.TestCase):

    def test_truncate_range(self):
        # el valor truncado cabe en nbits
        d = sha256(b"hola")
        for nbits in [16, 20, 24]:
            t = truncate(d, nbits)
            self.assertTrue(0 <= t < 2 ** nbits)

    def test_collision_is_real(self):
        # las dos cadenas son distintas pero su hash truncado coincide
        for nbits in [16, 20, 24]:
            s1, s2, hashes = find_collision(nbits)
            self.assertNotEqual(s1, s2)                       # cadenas distintas
            t1 = truncate(sha256(s1.encode()), nbits)
            t2 = truncate(sha256(s2.encode()), nbits)
            self.assertEqual(t1, t2)                          # mismo hash truncado
            self.assertGreater(hashes, 0)                     # se contaron hashes


if __name__ == "__main__":
    unittest.main()