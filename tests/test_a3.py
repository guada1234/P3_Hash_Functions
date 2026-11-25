import sys
import os
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sha256 import sha256, state_from_digest, padding


class TestA3(unittest.TestCase):

    def test_digest_base(self):
        # El hash normal de "the first part" (bullet 1 del enunciado)
        base = b"the first part"
        self.assertEqual(
            sha256(base).hex(),
            "d2bba6892bc661a48fd99f726bdf084a4e53e9644d03f06002eb2c1d11ac194d"
        )

    def test_resume_from_state(self):
        # Reanudar desde el digest como estado (bullet 2 del enunciado)
        base = b"the first part"
        digest = sha256(base)
        st = state_from_digest(digest)
        resumed = sha256(b"and the rest", state=st, already=64)
        self.assertEqual(
            resumed.hex(),
            "cb32e653bcd5ed0800832787b264fab57a61f652a391177224fa3cbb1aab740d"
        )

    def test_resume_equals_direct(self):
        # Bullet 2 == bullet 3: reanudar es lo mismo que hashear mensaje+padding+resto
        base = b"the first part"
        digest = sha256(base)
        st = state_from_digest(digest)
        resumed = sha256(b"and the rest", state=st, already=64)
        direct = sha256(base + padding(len(base)) + b"and the rest")
        self.assertEqual(resumed.hex(), direct.hex())

    def test_state_from_digest_roundtrip(self):
        # state_from_digest es el inverso del paso final: 32 bytes -> 8 números -> 32 bytes
        digest = sha256(b"abc")
        st = state_from_digest(digest)
        self.assertEqual(len(st), 8)                       # son 8 vasos
        rebuilt = b"".join(w.to_bytes(4, "big") for w in st)
        self.assertEqual(rebuilt, digest)                  # al rearmar sale el digest

    def test_backward_compatible(self):
        # Sin state ni already, debe comportarse como el sha256 normal
        self.assertEqual(
            sha256(b"abc").hex(),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        )


if __name__ == "__main__":
    unittest.main()