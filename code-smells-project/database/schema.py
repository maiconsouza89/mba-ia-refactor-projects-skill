"""Criação das tabelas (idempotente) e migração das chaves estrangeiras em bancos antigos."""
import logging

logger = logging.getLogger(__name__)

PRODUTOS = """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""

USUARIOS = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""

PEDIDOS = """
    CREATE TABLE IF NOT EXISTS {nome} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER REFERENCES usuarios(id) ON DELETE RESTRICT,
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""

ITENS_PEDIDO = """
    CREATE TABLE IF NOT EXISTS {nome} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER REFERENCES pedidos(id) ON DELETE CASCADE,
        produto_id INTEGER REFERENCES produtos(id) ON DELETE SET NULL,
        quantidade INTEGER,
        preco_unitario REAL
    )
"""

# tabela -> (DDL, colunas copiadas na migração)
_TABELAS_COM_FK = (
    ("pedidos", PEDIDOS, "id, usuario_id, status, total, criado_em"),
    ("itens_pedido", ITENS_PEDIDO, "id, pedido_id, produto_id, quantidade, preco_unitario"),
)


def init_schema(conn):
    conn.execute(PRODUTOS)
    conn.execute(USUARIOS)
    for nome, ddl, _ in _TABELAS_COM_FK:
        conn.execute(ddl.format(nome=nome))
    conn.commit()
    _migrar_foreign_keys(conn)


def _migrar_foreign_keys(conn):
    """Recria, preservando os dados, as tabelas criadas antes da declaração das FOREIGN KEYs."""
    pendentes = [t for t in _TABELAS_COM_FK if not conn.execute(f"PRAGMA foreign_key_list({t[0]})").fetchall()]
    if not pendentes:
        return

    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.execute("BEGIN IMMEDIATE")
        try:
            for nome, ddl, colunas in pendentes:
                conn.execute(ddl.format(nome=nome + "_nova"))
                conn.execute(f"INSERT INTO {nome}_nova ({colunas}) SELECT {colunas} FROM {nome}")
                conn.execute(f"DROP TABLE {nome}")
                conn.execute(f"ALTER TABLE {nome}_nova RENAME TO {nome}")
        except BaseException:
            conn.rollback()
            raise
        conn.commit()
    finally:
        conn.execute("PRAGMA foreign_keys = ON")

    logger.info("FOREIGN KEYs adicionadas em: %s", ", ".join(t[0] for t in pendentes))
    violacoes = conn.execute("PRAGMA foreign_key_check").fetchall()
    if violacoes:
        logger.warning("%d linha(s) existentes violam FOREIGN KEY", len(violacoes))
