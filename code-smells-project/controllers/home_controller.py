"""Rotas informativas: índice da API e health check (sem dados sensíveis)."""
from flask import jsonify

ENDPOINTS = {
    "produtos": "/produtos",
    "usuarios": "/usuarios",
    "pedidos": "/pedidos",
    "login": "/login",
    "relatorios": "/relatorios/vendas",
    "health": "/health",
}


class HomeController:
    def __init__(self, produtos, usuarios, pedidos, versao, ambiente):
        self._produtos = produtos
        self._usuarios = usuarios
        self._pedidos = pedidos
        self._versao = versao
        self._ambiente = ambiente

    def index(self):
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": self._versao,
            "endpoints": ENDPOINTS,
        })

    def verificar_saude(self):
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": self._produtos.contar(),
                "usuarios": self._usuarios.contar(),
                "pedidos": self._pedidos.contar(),
            },
            "versao": self._versao,
            "ambiente": self._ambiente,
        }), 200
