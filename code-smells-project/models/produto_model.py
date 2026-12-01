"""Model de produtos: acesso a dados e regras da entidade. Conexão injetada."""
from models.errors import NotFoundError

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"
NOME_MIN = 2
NOME_MAX = 200

_CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def produto_from_row(row):
    return {campo: row[campo] for campo in _CAMPOS}


class ProdutoModel:
    def __init__(self, db):
        self._db = db

    def listar_produtos(self):
        rows = self._db.connection().execute("SELECT * FROM produtos").fetchall()
        return [produto_from_row(row) for row in rows]

    def obter_produto(self, produto_id):
        row = self._db.connection().execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
        if row is None:
            raise NotFoundError("Produto não encontrado")
        return produto_from_row(row)

    def criar_produto(self, nome, descricao, preco, estoque, categoria):
        with self._db.transaction() as conn:
            cursor = conn.execute(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
                (nome, descricao, preco, estoque, categoria),
            )
        return cursor.lastrowid

    def atualizar_produto(self, produto_id, nome, descricao, preco, estoque, categoria):
        with self._db.transaction() as conn:
            cursor = conn.execute(
                "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
                (nome, descricao, preco, estoque, categoria, produto_id),
            )
            if cursor.rowcount == 0:
                raise NotFoundError("Produto não encontrado")

    def remover_produto(self, produto_id):
        """Remove o produto; itens de pedido que o referenciam mantêm o histórico com produto_id nulo."""
        with self._db.transaction() as conn:
            conn.execute("UPDATE itens_pedido SET produto_id = NULL WHERE produto_id = ?", (produto_id,))
            if conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,)).rowcount == 0:
                raise NotFoundError("Produto não encontrado")

    def pesquisar_produtos(self, termo, categoria=None, preco_min=None, preco_max=None):
        clausulas = []
        parametros = []
        if termo:
            clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
            parametros += ["%" + termo + "%", "%" + termo + "%"]
        if categoria:
            clausulas.append("categoria = ?")
            parametros.append(categoria)
        if preco_min:
            clausulas.append("preco >= ?")
            parametros.append(preco_min)
        if preco_max:
            clausulas.append("preco <= ?")
            parametros.append(preco_max)

        query = "SELECT * FROM produtos WHERE 1=1" + "".join(" AND " + c for c in clausulas)
        rows = self._db.connection().execute(query, parametros).fetchall()
        return [produto_from_row(row) for row in rows]

    def contar(self):
        return self._db.connection().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
