import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mac import hmac_sha256
from forge import forge


class TestHmac(unittest.TestCase):

    def test_published_vectors(self):
        vectors = [
            (b"\x0b" * 20, b"Hi There",
             "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7"),
            (b"Jefe", b"what do ya want for nothing?",
             "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"),
            (b"secret", b"user=student&role=guest",
             "b4d022e95ee9053940f3514268c414bbc5571d891a3430487fc2e59a07e8039c"),
        ]
        for key, msg, expected in vectors:
            self.assertEqual(hmac_sha256(key, msg).hex(), expected)

    def test_length_extension_fails(self):
        # el ataque de C1 NO debe verificar contra HMAC
        key = b"clave-secreta-18b!"
        msg = b"user=student&role=guest&expires=2026-12-31"
        tag = hmac_sha256(key, msg)
        extended, forged = forge(msg, tag, 18, b"&role=admin")
        self.assertNotEqual(hmac_sha256(key, extended), forged)


if __name__ == "__main__":
    unittest.main()