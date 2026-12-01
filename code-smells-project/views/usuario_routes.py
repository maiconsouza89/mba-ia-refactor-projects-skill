"""Rotas de usuários e login. Listagem e consulta de usuários exigem token de admin."""
from flask import Blueprint


def usuario_routes(ctrl, require_admin):
    bp = Blueprint("usuarios", __name__)
    bp.add_url_rule("/usuarios", "listar_usuarios", require_admin(ctrl.listar_usuarios), methods=["GET"])
    bp.add_url_rule("/usuarios/<int:usuario_id>", "obter_usuario", require_admin(ctrl.obter_usuario), methods=["GET"])
    bp.add_url_rule("/usuarios", "criar_usuario", ctrl.criar_usuario, methods=["POST"])
    bp.add_url_rule("/login", "login", ctrl.login, methods=["POST"])
    return bp
