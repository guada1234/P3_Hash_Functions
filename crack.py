import hashlib
import time


def crack_unsalted(hashes: list[str], dictionary: list[str]) -> dict[str, str]:
    # Precalcular el hash de cada palabra del diccionario una sola vez
    tabla = {}                              # hash -> contraseña
    for pw in dictionary:
        h = hashlib.sha256(pw.encode()).hexdigest()
        tabla[h] = pw

    # Buscar cada hash objetivo en la tabla
    resultado = {}
    for target in hashes:
        if target in tabla:
            resultado[target] = tabla[target]
    return resultado


if __name__ == "__main__":
    hashes = [
        "6382deaf1f5dc6e792b76db4a4a7bf2ba468884e000b25e7928e621e27fb23cb",
        "a941a4c4fd0c01cddef61b8be963bf4c1e2b0811c037ce3f1835fddf6ef6c223",
        "203b70b5ae883932161bbd0bded9357e763e63afce98b16230be33f0b94c2cc5",
        "a9c43be948c5cabd56ef2bacffb77cdaa5eec49dd5eb0cc4129cf3eda5f0e74c",
        "e4ad93ca07acb8d908a3aa41e920ea4f4ef4f26e7f86cf8291c5db289780a5ae",
        "65e84be33532fb784c48129675f9eff3a682b27168c0ea744b2cf58ee02337c5",
        "000c285457fc971f862a79b786476c78812c8897063c6fa9c045f579a3b2d63f",
        "1c8bfe8f801d79745c4631d09fff36c82aa37fc4cce4fc946683d7b336b63032",
    ]

    # Diccionario de contraseñas comunes (lista top habitual)
    dictionary = [
        "123456", "password", "12345678", "qwerty", "123456789", "12345", "1234",
        "111111", "1234567", "dragon", "123123", "baseball", "abc123", "football",
        "monkey", "letmein", "shadow", "master", "666666", "qwertyuiop", "123321",
        "mustang", "1234567890", "michael", "654321", "superman", "1qaz2wsx",
        "7777777", "121212", "000000", "qazwsx", "123qwe", "killer", "trustno1",
        "jordan", "jennifer", "zxcvbnm", "asdfgh", "hunter", "buster", "soccer",
        "harley", "batman", "andrew", "tigger", "sunshine", "iloveyou", "2000",
        "charlie", "robert", "thomas", "hockey", "ranger", "daniel", "starwars",
        "klaster", "112233", "george", "computer", "michelle", "jessica", "pepper",
        "1111", "zxcvbn", "555555", "11111111", "131313", "freedom", "777777",
        "pass", "maggie", "159753", "aaaaaa", "ginger", "princess", "joshua",
        "cheese", "amanda", "summer", "love", "ashley", "nicole", "chelsea",
        "biteme", "matthew", "access", "yankees", "987654321", "dallas", "austin",
        "thunder", "taylor", "matrix", "minecraft", "admin", "welcome", "login",
    ]

    t0 = time.time()
    recuperadas = crack_unsalted(hashes, dictionary)
    dt = time.time() - t0

    print("=== D1: Contraseñas recuperadas ===")
    for h in hashes:
        print(f"  {recuperadas.get(h, '??'):12}  {h[:16]}...")
    print(f"\nDiccionario: {len(dictionary)} palabras")
    print(f"Hashes calculados: {len(dictionary)}")
    print(f"Tiempo: {dt*1000:.2f} ms")