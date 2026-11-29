from sha256 import sha256
import hmac as _hmac

def naive_mac(key: bytes, msg: bytes) -> bytes:
    return sha256(key + msg)


def naive_verify(key: bytes, msg: bytes, tag: bytes) -> bool:
    # recalcular la etiqueta correcta para este mensaje
    expected = naive_mac(key, msg)

    # comparar con la etiqueta recibida, en tiempo constante
    return _hmac.compare_digest(expected, tag)



BLOCK_SIZE = 64   # SHA-256 trabaja en bloques de 64 bytes


def hmac_sha256(key: bytes, msg: bytes) -> bytes:
    # si la clave es más larga que un bloque, se hashea primero para acortarla
    if len(key) > BLOCK_SIZE:
        key = sha256(key)

    # rellenar la clave con ceros hasta llegar a 64 bytes
    key = key + b'\x00' * (BLOCK_SIZE - len(key))

    # mezclar la clave con las dos constantes de relleno (ipad y opad)
    ipad = bytes(k ^ 0x36 for k in key)   # para el hash interior
    opad = bytes(k ^ 0x5c for k in key)   # para el hash exterior

    # hash interior: clave⊕ipad seguido del mensaje
    inner = sha256(ipad + msg)

    # hash exterior: clave⊕opad seguido del resultado interior
    return sha256(opad + inner)



if __name__ == "__main__":
    import os
    from forge import forge

    # el servidor ahora usa HMAC
    key = os.urandom(18)
    msg = b"user=student&role=guest&expires=2026-12-31"
    tag = hmac_sha256(key, msg)

    extended, forged = forge(msg, tag, 18, b"&role=admin")
    ok = _hmac.compare_digest(hmac_sha256(key, extended), forged)
    print("El ataque de length extension contra HMAC verifica?:", ok)
    print("(False = el ataque falla, HMAC resiste)")