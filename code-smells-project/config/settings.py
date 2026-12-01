"""Configuração da aplicação: lê o ambiente, aplica defaults e expõe um objeto imutável."""
import logging
import os
import secrets
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    secret_key: str
    debug: bool
    host: str
    port: int
    database_path: str
    cors_origins: tuple
    app_version: str
    app_env: str
    seed_admin_password: str
    seed_cliente_password: str
    admin_token: str


def _env_bool(name, default):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


def _env_secret(name, aviso):
    """Segredo lido do ambiente; ausente → valor aleatório. O aviso cita só o nome da variável, nunca o valor."""
    valor = os.environ.get(name)
    if valor:
        return valor
    logger.warning("%s ausente; usando valor aleatório (%s)", name, aviso)
    return secrets.token_hex(32)


def _admin_token():
    """Token das rotas protegidas. Ausente → string vazia: o middleware de auth nega todo acesso (401)."""
    valor = os.environ.get("ADMIN_TOKEN", "").strip()
    if not valor:
        logger.warning("ADMIN_TOKEN ausente; rotas administrativas/destrutivas vão negar todo acesso (401)")
    return valor


def load_settings():
    cors_origins = tuple(
        origem.strip() for origem in os.environ.get("CORS_ORIGINS", "*").split(",") if origem.strip()
    ) or ("*",)
    if "*" in cors_origins:
        logger.warning("CORS_ORIGINS ausente ou '*'; qualquer origem é aceita")

    return Settings(
        secret_key=_env_secret("SECRET_KEY", "sessões não sobrevivem a restart"),
        debug=_env_bool("APP_DEBUG", "false"),
        host=os.environ.get("APP_HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "5000")),
        database_path=os.environ.get("DATABASE_PATH", "loja.db"),
        cors_origins=cors_origins,
        app_version=os.environ.get("APP_VERSION", "1.0.0"),
        app_env=os.environ.get("APP_ENV", "producao"),
        seed_admin_password=_env_secret(
            "SEED_ADMIN_PASSWORD", "usado só se o seed criar o usuário admin"
        ),
        seed_cliente_password=_env_secret(
            "SEED_CLIENTE_PASSWORD", "usado só se o seed criar os usuários cliente"
        ),
        admin_token=_admin_token(),
    )
