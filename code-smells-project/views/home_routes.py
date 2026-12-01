"""Rotas informativas: índice e health check."""
from flask import Blueprint


def home_routes(ctrl):
    bp = Blueprint("home", __name__)
    bp.add_url_rule("/", "index", ctrl.index, methods=["GET"])
    bp.add_url_rule("/health", "verificar_saude", ctrl.verificar_saude, methods=["GET"])
    return bp
