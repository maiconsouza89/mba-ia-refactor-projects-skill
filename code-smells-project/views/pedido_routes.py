"""Rotas de pedidos e relatório de vendas. Listagem geral, mudança de status e relatório exigem token de admin."""
from flask import Blueprint


def pedido_routes(ctrl, require_admin):
    bp = Blueprint("pedidos", __name__)
    bp.add_url_rule("/pedidos", "criar_pedido", ctrl.criar_pedido, methods=["POST"])
    bp.add_url_rule("/pedidos", "listar_todos_pedidos", require_admin(ctrl.listar_todos_pedidos), methods=["GET"])
    bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", ctrl.listar_pedidos_usuario, methods=["GET"])
    bp.add_url_rule(
        "/pedidos/<int:pedido_id>/status", "atualizar_status_pedido",
        require_admin(ctrl.atualizar_status_pedido), methods=["PUT"],
    )
    bp.add_url_rule("/relatorios/vendas", "relatorio_vendas", require_admin(ctrl.relatorio_vendas), methods=["GET"])
    return bp
