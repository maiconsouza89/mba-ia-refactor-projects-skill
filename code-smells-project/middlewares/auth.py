"""Autorização das rotas administrativas/destrutivas por token de admin (vindo da config)."""
import functools
import hmac

from flask import request

from models.errors import UnauthorizedError

_BEARER = "Bearer "


def _token_da_requisicao():
    autorizacao = request.headers.get("Authorization", "")
    if autorizacao.startswith(_BEARER):
        return autorizacao[len(_BEARER):].strip()
    return request.headers.get("X-Admin-Token", "").strip()


class AdminAuth:
    def __init__(self, admin_token):
        self._admin_token = admin_token

    def require_admin(self, view):
        """Decorator aplicado na definição da rota: sem token válido → UnauthorizedError (401).

        Sem token configurado (`ADMIN_TOKEN` ausente), nenhuma requisição é aceita.
        """
        @functools.wraps(view)
        def protegida(*args, **kwargs):
            token = _token_da_requisicao()
            if (
                not self._admin_token
                or not token
                or not hmac.compare_digest(token.encode(), self._admin_token.encode())
            ):
                raise UnauthorizedError("Acesso negado: token de administrador ausente ou inválido")
            return view(*args, **kwargs)
        return protegida
