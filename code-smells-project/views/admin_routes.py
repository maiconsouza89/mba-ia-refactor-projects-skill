"""Rotas administrativas: todas exigem token de admin."""
from flask import Blueprint


def admin_routes(ctrl, require_admin):
    bp = Blueprint("admin", __name__)
    bp.add_url_rule("/admin/reset-db", "resetar_base", require_admin(ctrl.resetar_base), methods=["POST"])
    bp.add_url_rule("/admin/query", "executar_consulta", require_admin(ctrl.executar_consulta), methods=["POST"])
    return bp
