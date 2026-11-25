
def padding(msglen: int) -> bytes:
    # calcula y devuelve los bytes de relleno que SHA-256 añadiría a un mensaje de msglen bytes

    bit_len = msglen * 8  # cantidad de bits del mensaje original
    padding = b'\x80'  # después del mensaje, agregamos un bit 1 y tantos bits 0 como haga falta
    
    after_msg = msglen + 1          # bytes ocupados: el mensaje + el byte 0x80
    pos_in_block = after_msg % 64   # posición dentro del bloque actual (0..63)
    to_length_field = 56 - pos_in_block   # bytes que faltan hasta la posición 56
    zero_bytes = to_length_field % 64     # si sale negativo, da la vuelta al siguiente bloque

    padding += b'\x00' * zero_bytes
    padding += bit_len.to_bytes(8, byteorder='big')
    return padding

H_INIT = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
]

# Constantes de ronda: 64 palabras (raíces cúbicas de los 64 primeros primos)
K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]

MASK = 0xFFFFFFFF  # recorta a 32 bits tras cada suma

def rotr(x, n):
    # mueve los bits n posiciones a la derecha en círculo (los que salen reentran)
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF

def ch(x, y, z):
    # "elegir": el bit de x decide si coger el de y o el de z
    return (x & y) ^ (~x & z)

def maj(x, y, z):
    # "mayoría": devuelve el bit que esté en mayoría entre x, y, z
    return (x & y) ^ (x & z) ^ (y & z)

def big_sigma0(x):
    # aspa grande 0: tres rotaciones mezcladas con XOR (se usa en las rondas)
    return rotr(x, 2) ^ rotr(x, 13) ^ rotr(x, 22)

def big_sigma1(x):
    # aspa grande 1: tres rotaciones mezcladas con XOR (se usa en las rondas)
    return rotr(x, 6) ^ rotr(x, 11) ^ rotr(x, 25)

def small_sigma0(x):
    # aspa pequeña 0: dos rotaciones + un desplazamiento (se usa en el schedule)
    return rotr(x, 7) ^ rotr(x, 18) ^ (x >> 3)

def small_sigma1(x):
    # aspa pequeña 1: dos rotaciones + un desplazamiento (se usa en el schedule)
    return rotr(x, 17) ^ rotr(x, 19) ^ (x >> 10)


def compress(state: list[int], block: bytes) -> list[int]:
    MASK = 0xFFFFFFFF  # recorta a 32 bits tras cada suma

    W = []
    # primeras 16 palabras de 32 bits (4 bytes) del bloque
    for i in range(0, 64, 4):
        four_bytes = block[i:i+4]                     # agarrar 4 bytes
        number = int.from_bytes(four_bytes, "big")    # convertirlos en número
        W.append(number)                           

    # las 48 siguientes (fabricarlas con las anteriores)
    for t in range(16, 64):
        s0 = small_sigma0(W[t-15])                    # mezclar una palabra cercana
        s1 = small_sigma1(W[t-2])                     # mezclar otra palabra cercana
        total = s1 + W[t-7] + s0 + W[t-16]            # combinar 4 palabras anteriores
        W.append(total & MASK)                        # recortar a 32 bits y guardar

    # inicializar los 8 vasos con el estado de entrada
    a, b, c, d, e, f, g, h = state

    # realizar 64 rondas de compresión
    for t in range(64):
        T1 = (h + big_sigma1(e) + ch(e, f, g) + K[t] + W[t]) & MASK
        T2 = (big_sigma0(a) + maj(a, b, c)) & MASK
        h = g
        g = f
        f = e
        e = (d + T1) & MASK
        d = c
        c = b
        b = a
        a = (T1 + T2) & MASK

    # sumar el resultado al estado de entrada y devolver los 8 vasos nuevos 
    worked = [a, b, c, d, e, f, g, h]
    return [(state[i] + worked[i]) & MASK for i in range(8)]


def sha256(data: bytes) -> bytes:
    # rellenar el mensaje hasta un múltiplo de 64 bytes
    data_padded = data + padding(len(data))

    # empezar con los 8 vasos con su inicial
    state = H_INIT.copy()

    # batir el mensaje trozo a trozo (bloques de 64 bytes)
    for i in range(0, len(data_padded), 64):
        block = data_padded[i:i+64]
        state = compress(state, block)

    # juntar los 8 vasos finales en 32 bytes y devolverlos
    return b"".join(word.to_bytes(4, "big") for word in state)





def sha256(data: bytes, state: list[int] = None, already: int = 0) -> bytes:
    # Calcular la longitud total del mensaje (lo ya batido + lo nuevo)
    total_len = already + len(data)

    # rellenar con el padding correspondiente a esa longitud total
    pad = padding(total_len)
    data_padded = data + pad

    # elegir los vasos de arranque:
    if state is None:
        state = H_INIT.copy()
    else:
        state = state.copy()

    # batir el mensaje trozo a trozo (bloques de 64 bytes)
    for i in range(0, len(data_padded), 64):
        block = data_padded[i:i+64]
        state = compress(state, block)

    result = b""
    for word in state:
        result += word.to_bytes(4, "big")
    return result


def state_from_digest(digest: bytes) -> list[int]:
    # convierte un digest de 32 bytes en los 8 vasos (lista de 8 enteros de 32 bits)
    state = []
    for i in range(0, 32, 4):
        four_bytes = digest[i:i+4]                   # coger 4 bytes
        number = int.from_bytes(four_bytes, "big")   # convertirlos en número
        state.append(number)                         # guardarlo
    return state