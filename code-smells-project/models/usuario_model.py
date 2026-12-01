"""Model de usuários: acesso a dados e autenticação. Conexão injetada."""
from models.errors import ConflictError, NotFoundError, UnauthorizedError
from models.senha import hash_senha, verificar_senha

PAPEL_CLIENTE = "cliente"
PAPEL_ADMIN = "admin"
SENHA_MIN = 6

# Serialização por lista permitida: `senha` nunca sai do model.
CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
_CAMPOS_LOGIN = ("id", "nome", "email", "tipo")


def usuario_to_dict(row, campos=CAMPOS_PUBLICOS):
    return {campo: row[campo] for campo in campos}


class UsuarioModel:
    def __init__(self, db):
        self._db = db

    def listar_usuarios(self):
        rows = self._db.connection().execute("SELECT * FROM usuarios").fetchall()
        return [usuario_to_dict(row) for row in rows]

    def obter_usuario(self, usuario_id):
        row = self._db.connection().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if row is None:
            raise NotFoundError("Usuário não encontrado")
        return usuario_to_dict(row)

    def autenticar(self, email, senha):
        """Busca por email e confere a senha pelo hash. Senha legada em texto puro é aceita e regravada com hash."""
        candidatos = self._db.connection().execute(
            "SELECT * FROM usuarios WHERE email = ? ORDER BY id", (email,)
        ).fetchall()
        for row in candidatos:
            confere, regravar = verificar_senha(senha, row["senha"])
            if not confere:
                continue
            if regravar:
                self._regravar_senha(row["id"], senha)
            return usuario_to_dict(row, _CAMPOS_LOGIN)
        raise UnauthorizedError("Email ou senha inválidos")

    def _regravar_senha(self, usuario_id, senha):
        with self._db.transaction() as conn:
            conn.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (hash_senha(senha), usuario_id))

    def criar_usuario(self, nome, email, senha, tipo=PAPEL_CLIENTE):
        senha_hash = hash_senha(senha)
        with self._db.transaction() as conn:
            if conn.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone() is not None:
                raise ConflictError("Email já cadastrado")
            cursor = conn.execute(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                (nome, email, senha_hash, tipo),
            )
        return cursor.lastrowid

    def contar(self):
        return self._db.connection().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
