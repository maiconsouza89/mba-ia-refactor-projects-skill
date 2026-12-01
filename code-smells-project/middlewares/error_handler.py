"""Único ponto que converte erro em resposta HTTP. Corpo de erro: {"erro": "<mensagem>"}."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from models.errors import ConflictError, DomainError, NotFoundError, UnauthorizedError, ValidationError

logger = logging.getLogger(__name__)

_STATUS_POR_ERRO = {
    ValidationError: 400,
    UnauthorizedError: 401,
    NotFoundError: 404,
    ConflictError: 409,
}

_MENSAGENS_HTTP = {
    400: "Requisição inválida",
    404: "Recurso não encontrado",
    405: "Método não permitido",
    415: "Tipo de conteúdo não suportado",
}

MENSAGEM_ERRO_INTERNO = "Erro interno do servidor"


def _erro(mensagem, status):
    return jsonify({"erro": mensagem}), status


def _domain_error(err):
    status = _STATUS_POR_ERRO.get(type(err))
    if status is None:
        return _unexpected_error(err)
    return _erro(str(err), status)


def _http_error(err):
    if err.code is None or err.code >= 500:
        logger.error("Erro HTTP %s: %s", err.code, err.description)
        return _erro(MENSAGEM_ERRO_INTERNO, err.code or 500)
    return _erro(_MENSAGENS_HTTP.get(err.code, err.name), err.code)


def _unexpected_error(err):
    logger.exception("Erro não tratado: %s", err)
    return _erro(MENSAGEM_ERRO_INTERNO, 500)


def register_error_handlers(app):
    app.register_error_handler(DomainError, _domain_error)
    app.register_error_handler(HTTPException, _http_error)
    app.register_error_handler(Exception, _unexpected_error)
