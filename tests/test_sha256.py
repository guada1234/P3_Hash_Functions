import sys
import os
import hashlib
import random
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sha256 import sha256


class TestSha256(unittest.TestCase):

    def test_published_vectors(self):
        # Los 4 vectores del enunciado
        vectors = {
            b"": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            b"abc": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            b"cryptography": "e06554818e902b4ba339f066967c0000da3fcda4fd7eb4ef89c124fa78bda419",
            b"Cryptography": "b584eec728548aced5a66c0267dd520a00871b5e7b735b2d8202f86719f61857",
        }
        for msg, expected in vectors.items():
            self.assertEqual(sha256(msg).hex(), expected,
                             f"hash incorrecto para {msg!r}")

    def test_longer_than_one_block(self):
        # Mensaje de más de 64 bytes (varios bloques)
        msg = b"A" * 200
        self.assertEqual(sha256(msg).hex(), hashlib.sha256(msg).hexdigest())

    def test_exactly_64_bytes(self):
        # Mensaje de longitud exactamente 64 bytes (frontera de bloque)
        msg = b"B" * 64
        self.assertEqual(sha256(msg).hex(), hashlib.sha256(msg).hexdigest())

    def test_random_against_hashlib(self):
        # 100 entradas aleatorias de longitud aleatoria, comparadas con hashlib
        random.seed(12345)  # semilla fija: el test es reproducible
        for _ in range(100):
            length = random.randint(0, 200)
            msg = bytes(random.randint(0, 255) for _ in range(length))
            self.assertEqual(sha256(msg).hex(), hashlib.sha256(msg).hexdigest(),
                             f"falla con mensaje de {length} bytes")

    def test_around_block_boundary(self):
        # Longitudes justo alrededor de la frontera de 64 bytes
        for length in [55, 56, 63, 64, 65, 119, 120]:
            msg = bytes(random.randint(0, 255) for _ in range(length))
            self.assertEqual(sha256(msg).hex(), hashlib.sha256(msg).hexdigest(),
                             f"falla en longitud frontera {length}")


if __name__ == "__main__":
    unittest.main()