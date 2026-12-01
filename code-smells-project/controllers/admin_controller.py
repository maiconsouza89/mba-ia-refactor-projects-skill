"""Controller administrativo: reset da base e consultas de leitura pré-definidas."""
import logging

from flask import jsonify, request

from controllers.validators import validar_consulta

logger = logging.getLogger(__name__)


class AdminController:
    def __init__(self, admin):
        self._admin = admin

    def resetar_base(self):
        self._admin.resetar_base()
        logger.warning("Banco de dados resetado")
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    def executar_consulta(self):
        consulta = validar_consulta(request.get_json(silent=True))
        linhas = self._admin.executar_consulta(consulta)
        return jsonify({"dados": linhas, "sucesso": True}), 200
