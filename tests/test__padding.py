import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sha256 import padding


class TestPadding(unittest.TestCase):

    # (msglen, padding_bytes, total_blocks, last_8_hex) — tabla del enunciado
    TABLE = [
        (0,    64,  1, "0000000000000000"),
        (3,    61,  1, "0000000000000018"),
        (55,    9,  1, "00000000000001b8"),
        (56,   72,  2, "00000000000001c0"),
        (63,   65,  2, "00000000000001f8"),
        (64,   64,  2, "0000000000000200"),
        (119,   9,  2, "00000000000003b8"),
        (1000, 24, 16, "0000000000001f40"),
    ]

    def test_padding_length(self):
        # El nº de bytes de padding coincide con la tabla
        for msglen, pad_bytes, _, _ in self.TABLE:
            self.assertEqual(len(padding(msglen)), pad_bytes,
                             f"padding incorrecto para msglen={msglen}")

    def test_total_is_multiple_of_64(self):
        # mensaje + padding siempre múltiplo de 64
        for msglen, _, _, _ in self.TABLE:
            total = msglen + len(padding(msglen))
            self.assertEqual(total % 64, 0,
                             f"total no múltiplo de 64 para msglen={msglen}")

    def test_total_blocks(self):
        # nº de bloques correcto
        for msglen, _, blocks, _ in self.TABLE:
            total = msglen + len(padding(msglen))
            self.assertEqual(total // 64, blocks,
                             f"nº de bloques incorrecto para msglen={msglen}")

    def test_starts_with_0x80(self):
        # el padding siempre empieza por el byte 0x80
        for msglen, _, _, _ in self.TABLE:
            self.assertEqual(padding(msglen)[0], 0x80,
                             f"no empieza por 0x80 para msglen={msglen}")

    def test_last_8_bytes_are_length(self):
        # los últimos 8 bytes son la longitud en bits
        for msglen, _, _, last8 in self.TABLE:
            self.assertEqual(padding(msglen)[-8:].hex(), last8,
                             f"longitud final incorrecta para msglen={msglen}")

    def test_middle_is_all_zeros(self):
        # entre el 0x80 y los 8 bytes de longitud, todo ceros
        for msglen, _, _, _ in self.TABLE:
            pad = padding(msglen)
            middle = pad[1:-8]
            self.assertEqual(middle, b"\x00" * len(middle),
                             f"relleno intermedio no es todo ceros para msglen={msglen}")

    def test_boundary_55_56(self):
        # el caso crítico: 55 cabe en 1 bloque, 56 salta a 2
        self.assertEqual(len(padding(55)), 9)    # 1 bloque
        self.assertEqual(len(padding(56)), 72)   # 2 bloques


if __name__ == "__main__":
    unittest.main()