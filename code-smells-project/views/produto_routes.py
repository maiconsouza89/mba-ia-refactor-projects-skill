"""Rotas de produtos: URL + método → controller. `require_admin` protege a rota destrutiva."""
from flask import Blueprint


def produto_routes(ctrl, require_admin):
    bp = Blueprint("produtos", __name__)
    bp.add_url_rule("/produtos", "listar_produtos", ctrl.listar_produtos, methods=["GET"])
    bp.add_url_rule("/produtos/busca", "pesquisar_produtos", ctrl.pesquisar_produtos, methods=["GET"])
    bp.add_url_rule("/produtos/<int:produto_id>", "obter_produto", ctrl.obter_produto, methods=["GET"])
    bp.add_url_rule("/produtos", "criar_produto", ctrl.criar_produto, methods=["POST"])
    bp.add_url_rule("/produtos/<int:produto_id>", "atualizar_produto", ctrl.atualizar_produto, methods=["PUT"])
    bp.add_url_rule("/produtos/<int:produto_id>", "deletar_produto", require_admin(ctrl.deletar_produto), methods=["DELETE"])
    return bp
