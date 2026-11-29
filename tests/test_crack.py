import sys
import os
import hashlib
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crack import crack_unsalted


class TestCrack(unittest.TestCase):

    def test_recovers_known(self):
        # hashes de contraseñas conocidas -> deben recuperarse
        words = ["qwerty", "dragon", "monkey", "noesta"]
        hashes = [hashlib.sha256(w.encode()).hexdigest()
                  for w in ["qwerty", "dragon", "monkey"]]
        result = crack_unsalted(hashes, words)
        self.assertEqual(result[hashes[0]], "qwerty")
        self.assertEqual(result[hashes[1]], "dragon")
        self.assertEqual(result[hashes[2]], "monkey")

    def test_missing_not_in_result(self):
        # un hash que no está en el diccionario no aparece
        h = hashlib.sha256(b"contrasena-rarisima-999").hexdigest()
        result = crack_unsalted([h], ["123456", "password"])
        self.assertNotIn(h, result)


if __name__ == "__main__":
    unittest.main()