"""Model de pedidos (com itens_pedido): acesso a dados, criação atômica e relatório. Conexão injetada."""
from itertools import groupby

from models.errors import NotFoundError, ValidationError


class StatusPedido:
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    ENVIADO = "enviado"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"


STATUS_VALIDOS = [
    StatusPedido.PENDENTE,
    StatusPedido.APROVADO,
    StatusPedido.ENVIADO,
    StatusPedido.ENTREGUE,
    StatusPedido.CANCELADO,
]

PRODUTO_NOME_DESCONHECIDO = "Desconhecido"

# Faixas de desconto do relatório: (faturamento acima de, taxa), da maior para a menor.
FAIXAS_DESCONTO = (
    (10000, 0.1),
    (5000, 0.05),
    (1000, 0.02),
)

_SELECT_ITENS = (
    "SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario, p.nome AS produto_nome "
    "FROM itens_pedido i LEFT JOIN produtos p ON p.id = i.produto_id "
)


def _pedido_from_row(row, itens):
    return {
        "id": row["id"],
        "usuario_id": row["usuario_id"],
        "status": row["status"],
        "total": row["total"],
        "criado_em": row["criado_em"],
        "itens": itens,
    }


def _item_from_row(row):
    return {
        "produto_id": row["produto_id"],
        "produto_nome": row["produto_nome"] if row["produto_nome"] is not None else PRODUTO_NOME_DESCONHECIDO,
        "quantidade": row["quantidade"],
        "preco_unitario": row["preco_unitario"],
    }


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0


class PedidoModel:
    def __init__(self, db):
        self._db = db

    def criar_pedido(self, usuario_id, itens):
        """Cria pedido, itens e baixa de estoque numa única transação. Lança ValidationError."""
        with self._db.transaction() as conn:
            if conn.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is None:
                raise ValidationError("Usuário " + str(usuario_id) + " não encontrado")

            produtos = self._carregar_produtos(conn, [item["produto_id"] for item in itens])

            total = 0
            for item in itens:
                produto = produtos.get(item["produto_id"])
                if produto is None:
                    raise ValidationError("Produto " + str(item["produto_id"]) + " não encontrado")
                if produto["estoque"] < item["quantidade"]:
                    raise ValidationError("Estoque insuficiente para " + produto["nome"])
                total = total + (produto["preco"] * item["quantidade"])

            pedido_id = conn.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, StatusPedido.PENDENTE, total),
            ).lastrowid

            for item in itens:
                produto = produtos[item["produto_id"]]
                conn.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                    (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
                )
                baixa = conn.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                    (item["quantidade"], item["produto_id"], item["quantidade"]),
                )
                if baixa.rowcount == 0:
                    raise ValidationError("Estoque insuficiente para " + produto["nome"])

        return {"pedido_id": pedido_id, "total": total}

    @staticmethod
    def _carregar_produtos(conn, produto_ids):
        """Um único SELECT para todos os produtos do pedido, indexados por id."""
        ids_distintos = sorted(set(produto_ids))
        marcadores = ", ".join("?" for _ in ids_distintos)
        rows = conn.execute(
            "SELECT id, nome, preco, estoque FROM produtos WHERE id IN (" + marcadores + ")", ids_distintos
        ).fetchall()
        return {row["id"]: row for row in rows}

    def _listar(self, usuario_id=None):
        """Duas queries no total: pedidos e, de uma vez, os itens de todos eles (com o nome do produto)."""
        conn = self._db.connection()
        if usuario_id is None:
            pedidos = conn.execute("SELECT * FROM pedidos").fetchall()
            itens = conn.execute(_SELECT_ITENS + "ORDER BY i.pedido_id, i.id").fetchall()
        else:
            pedidos = conn.execute("SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,)).fetchall()
            itens = conn.execute(
                _SELECT_ITENS
                + "WHERE i.pedido_id IN (SELECT id FROM pedidos WHERE usuario_id = ?) ORDER BY i.pedido_id, i.id",
                (usuario_id,),
            ).fetchall()

        itens_por_pedido = {
            pedido_id: [_item_from_row(item) for item in grupo]
            for pedido_id, grupo in groupby(itens, key=lambda item: item["pedido_id"])
        }
        return [_pedido_from_row(pedido, itens_por_pedido.get(pedido["id"], [])) for pedido in pedidos]

    def listar_pedidos_usuario(self, usuario_id):
        return self._listar(usuario_id)

    def listar_todos_pedidos(self):
        return self._listar()

    def atualizar_status_pedido(self, pedido_id, novo_status):
        with self._db.transaction() as conn:
            cursor = conn.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
            if cursor.rowcount == 0:
                raise NotFoundError("Pedido não encontrado")

    def contar(self):
        return self._db.connection().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]

    def _contar_por_status(self, conn, status):
        return conn.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", (status,)).fetchone()[0]

    def relatorio_vendas(self):
        conn = self._db.connection()

        total_pedidos = conn.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]

        faturamento = conn.execute("SELECT SUM(total) FROM pedidos").fetchone()[0]
        if faturamento is None:
            faturamento = 0

        pendentes = self._contar_por_status(conn, StatusPedido.PENDENTE)
        aprovados = self._contar_por_status(conn, StatusPedido.APROVADO)
        cancelados = self._contar_por_status(conn, StatusPedido.CANCELADO)

        desconto = calcular_desconto(faturamento)

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0
        }
