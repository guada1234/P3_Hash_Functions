
import random
from sha256 import sha256

# si cambio un bit diminuto del mensaje, ¿cuánto cambia el hash?
def avalanche(trials: int, msglen: int, seed: int) -> list[int]:
    rng = random.Random(seed)   # generador reproducible a partir de la semilla
    counts = []                 # aquí guardamos los bits cambiados de cada trial

    for _ in range(trials):

        # crear un mensaje aleatorio de msglen bytes
        msg = bytearray()
        for _ in range(msglen):
            msg.append(rng.randrange(256))   # un byte al azar (0..255)

        # elegir un bit al azar y voltearlo (hacer una copia modificada)
        byte_index = rng.randrange(msglen)   # qué byte cambiar
        bit_index = rng.randrange(8)         # qué bit dentro de ese byte
        flipped = bytearray(msg)             # copia del mensaje
        flipped[byte_index] ^= (1 << bit_index)   # voltear ese único bit

        # hashear el original y el modificado
        h1 = sha256(bytes(msg))
        h2 = sha256(bytes(flipped))

        # contar cuántos de los 256 bits de salida son distintos
        changed = 0
        for i in range(32):          # los dos hashes tienen 32 bytes
            diff = h1[i] ^ h2[i]     # XOR: deja a 1 los bits distintos
            changed += bin(diff).count("1")   # contar esos unos
        counts.append(changed)

    return counts

def truncate(digest: bytes, nbits: int) -> int:
    # agarra solo los primeros nbits del hash y los devuelve como número
    full = int.from_bytes(digest, "big")   # los 256 bits como un número
    return full >> (256 - nbits)           # quedarse con los nbits de arriba


def find_collision(nbits: int) -> tuple[str, str, int]:
    seen = {}      # digest truncado -> cadena que lo produjo
    i = 0
    while True:
        s = str(i)           
        t = truncate(sha256(s.encode()), nbits) # hash truncado de esa cadena
        if t in seen:
            return (seen[t], s, i + 1)          # las 2 cadenas y nº de hashes
        seen[t] = s
        i += 1


if __name__ == "__main__":
    # --- B1: reporte del efecto avalancha ---
    counts = avalanche(trials=1000, msglen=32, seed=42)

    media = sum(counts) / len(counts)
    print("=== B1: Efecto avalancha ===")
    print(f"Trials: {len(counts)}")
    print(f"Media:  {media:.3f}  (teoría: 128)")
    print(f"Min:    {min(counts)}")
    print(f"Max:    {max(counts)}")

    print("\nHistograma (bins de 8 bits):")
    bins = [0] * 32
    for c in counts:
        bins[c // 8] += 1
    for i, n in enumerate(bins):
        if n > 0:
            inicio = i * 8
            print(f"  {inicio:3d}-{inicio+7:3d}: {'#' * n}  ({n})")

    # --- B2: paradoja del cumpleaños ---
    import math

    print("\n=== B2: Paradoja del cumpleaños ===")
    print(f"{'n':>3} {'cadena1':>8} {'cadena2':>8} {'hashes':>10} {'prediccion':>12} {'ratio':>7}")

    ns = [16, 20, 24, 28, 32, 36]
    log_hashes = []
    for n in ns:
        s1, s2, hashes = find_collision(n)
        pred = math.sqrt(math.pi / 2) * 2 ** (n / 2)
        ratio = hashes / pred
        log_hashes.append(math.log2(hashes))
        print(f"{n:>3} {s1:>8} {s2:>8} {hashes:>10} {pred:>12.0f} {ratio:>7.3f}")

    # Ajuste de recta por mínimos cuadrados: log2(hashes) = pendiente*n + b
    m = len(ns)
    mean_x = sum(ns) / m
    mean_y = sum(log_hashes) / m
    num = sum((ns[i] - mean_x) * (log_hashes[i] - mean_y) for i in range(m))
    den = sum((ns[i] - mean_x) ** 2 for i in range(m))
    pendiente = num / den
    print(f"\nPendiente ajustada: {pendiente:.4f}  (teoría: 0.5)")