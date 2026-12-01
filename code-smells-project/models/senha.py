"""Hash de senha com KDF adaptativo e salt (werkzeug.security, já instalado com o Flask)."""
import hmac

from werkzeug.security import check_password_hash, generate_password_hash

# Prefixos dos formatos gerados por generate_password_hash; o que não tem um deles é senha legada em texto puro.
_PREFIXOS_HASH = ("scrypt:", "pbkdf2:")


def hash_senha(senha):
    return generate_password_hash(senha)


def eh_hash_moderno(valor_gravado):
    return isinstance(valor_gravado, str) and valor_gravado.startswith(_PREFIXOS_HASH)


def verificar_senha(senha, valor_gravado):
    """Confere a senha contra o valor gravado. Devolve (confere, precisa_regravar_com_hash)."""
    if not valor_gravado:
        return False, False
    if eh_hash_moderno(valor_gravado):
        return check_password_hash(valor_gravado, senha), False
    confere = hmac.compare_digest(senha.encode(), str(valor_gravado).encode())
    return confere, confere
