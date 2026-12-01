"""Controller de pedidos e relatório de vendas: ler → validar → delegar → responder."""
from flask import jsonify, request

from controllers.validators import validar_pedido, validar_status


class PedidoController:
    def __init__(self, pedidos, pedido_service):
        self._pedidos = pedidos
        self._pedido_service = pedido_service

    def criar_pedido(self):
        usuario_id, itens = validar_pedido(request.get_json(silent=True))
        pedido_criado = self._pedido_service.criar(usuario_id, itens)
        return jsonify({
            "dados": pedido_criado,
            "sucesso": True,
            "mensagem": "Pedido criado com sucesso"
        }), 201

    def listar_pedidos_usuario(self, usuario_id):
        pedidos = self._pedidos.listar_pedidos_usuario(usuario_id)
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    def listar_todos_pedidos(self):
        pedidos = self._pedidos.listar_todos_pedidos()
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    def atualizar_status_pedido(self, pedido_id):
        novo_status = validar_status(request.get_json(silent=True))
        self._pedido_service.alterar_status(pedido_id, novo_status)
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200

    def relatorio_vendas(self):
        relatorio = self._pedidos.relatorio_vendas()
        return jsonify({"dados": relatorio, "sucesso": True}), 200
