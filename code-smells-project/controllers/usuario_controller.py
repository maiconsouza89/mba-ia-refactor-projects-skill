"""Controller de usuários e login: ler → validar → delegar → responder."""
import logging

from flask import jsonify, request

from controllers.validators import validar_login, validar_usuario

logger = logging.getLogger(__name__)


class UsuarioController:
    def __init__(self, usuarios):
        self._usuarios = usuarios

    def listar_usuarios(self):
        usuarios = self._usuarios.listar_usuarios()
        return jsonify({"dados": usuarios, "sucesso": True}), 200

    def obter_usuario(self, usuario_id):
        usuario = self._usuarios.obter_usuario(usuario_id)
        return jsonify({"dados": usuario, "sucesso": True}), 200

    def criar_usuario(self):
        campos = validar_usuario(request.get_json(silent=True))
        novo_id = self._usuarios.criar_usuario(**campos)
        logger.info("Usuário criado: id %s", novo_id)
        return jsonify({"dados": {"id": novo_id}, "sucesso": True}), 201

    def login(self):
        email, senha = validar_login(request.get_json(silent=True))
        usuario = self._usuarios.autenticar(email, senha)
        logger.info("Login bem-sucedido: usuário %s", usuario["id"])
        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
