"""Conexão SQLite com ciclo de vida por requisição."""
import sqlite3
from contextlib import closing, contextmanager

from flask import g

_G_KEY = "_sqlite_connection"


class Database:
    def __init__(self, path):
        self._path = path

    def connect(self):
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def connection(self):
        """Conexão da requisição atual: aberta no primeiro uso, fechada no teardown."""
        conn = g.get(_G_KEY)
        if conn is None:
            conn = self.connect()
            setattr(g, _G_KEY, conn)
        return conn

    @contextmanager
    def transaction(self):
        """Unidade atômica na conexão da requisição: commit ao sair, rollback e relança em erro."""
        conn = self.connection()
        if conn.in_transaction:
            conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
        except BaseException:
            conn.rollback()
            raise
        else:
            conn.commit()

    def close(self, exc=None):
        conn = g.pop(_G_KEY, None)
        if conn is not None:
            conn.close()

    def init_app(self, app):
        app.teardown_appcontext(self.close)

    def standalone(self):
        """Conexão fora de requisição (boot), fechada ao sair do bloco `with`."""
        return closing(self.connect())
