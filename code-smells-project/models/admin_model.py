"""Operações administrativas sobre a base: reset e consultas de leitura pré-definidas. Conexão injetada."""
import re

from models.errors import ValidationError

# Única forma de consulta via /admin/query: o texto recebido escolhe uma destas queries fixas;
# nada vindo do cliente é executado.
_CONSULTAS_PERMITIDAS = {
    "SELECT COUNT(*) AS TOTAL FROM PRODUTOS": "SELECT COUNT(*) AS total FROM produtos",
    "SELECT COUNT(*) AS TOTAL FROM USUARIOS": "SELECT COUNT(*) AS total FROM usuarios",
    "SELECT COUNT(*) AS TOTAL FROM PEDIDOS": "SELECT COUNT(*) AS total FROM pedidos",
    "SELECT COUNT(*) AS TOTAL FROM ITENS_PEDIDO": "SELECT COUNT(*) AS total FROM itens_pedido",
}


def _normalizar(sql):
    return re.sub(r"\s+", " ", sql).strip().rstrip(";").strip().upper()


class AdminModel:
    def __init__(self, db):
        self._db = db

    def resetar_base(self):
        """Apaga todos os dados, filhos antes dos pais, numa única transação."""
        with self._db.transaction() as conn:
            conn.execute("DELETE FROM itens_pedido")
            conn.execute("DELETE FROM pedidos")
            conn.execute("DELETE FROM produtos")
            conn.execute("DELETE FROM usuarios")

    def executar_consulta(self, sql):
        consulta = _CONSULTAS_PERMITIDAS.get(_normalizar(sql))
        if consulta is None:
            raise ValidationError("Query não permitida")
        rows = self._db.connection().execute(consulta).fetchall()
        return [dict(row) for row in rows]
