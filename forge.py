# forge.py
from sha256 import sha256, state_from_digest, padding


def forge(msg: bytes, tag: bytes, keylen: int, suffix: bytes): # suffix es el texto que el atacante quiere añadir al final del mensaje
    glue = padding(keylen + len(msg)) 
    extended = msg + glue + suffix
    state = state_from_digest(tag) # La etiqueta es el estado interno del hash; lo recuperamos para seguir procesando desde donde paró el servidor
    already = keylen + len(msg) + len(glue)  # bytes ya procesados antes del sufijo
    forged_tag = sha256(suffix, state=state, already=already) #continuar el hash desde el estado recuperado, añadiendo el sufijo: produce una etiqueta válida sin la clave
    return (extended, forged_tag)