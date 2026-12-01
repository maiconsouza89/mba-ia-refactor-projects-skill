"""Entry point (composition root): carrega a config, monta as dependências, registra rotas e middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import load_settings
from database.connection import Database
from database.schema import init_schema
from database.seed import seed
from models import AdminModel, PedidoModel, ProdutoModel, UsuarioModel
from models.senha import hash_senha
from services import NotificacaoService, PedidoService
from controllers import AdminController, HomeController, PedidoController, ProdutoController, UsuarioController
from middlewares import AdminAuth, register_error_handlers
from views import admin_routes, home_routes, pedido_routes, produto_routes, usuario_routes

logger = logging.getLogger(__name__)


def create_app(settings=None):
    settings = settings or load_settings()

    banco = Database(settings.database_path)
    with banco.standalone() as conn:
        init_schema(conn)
        seed(conn, settings.seed_admin_password, settings.seed_cliente_password, hash_senha)

    produtos = ProdutoModel(banco)
    usuarios = UsuarioModel(banco)
    pedidos = PedidoModel(banco)
    admin = AdminModel(banco)
    pedido_service = PedidoService(pedidos, NotificacaoService())

    produto_ctrl = ProdutoController(produtos)
    usuario_ctrl = UsuarioController(usuarios)
    pedido_ctrl = PedidoController(pedidos, pedido_service)
    admin_ctrl = AdminController(admin)
    home_ctrl = HomeController(produtos, usuarios, pedidos, versao=settings.app_version, ambiente=settings.app_env)

    require_admin = AdminAuth(settings.admin_token).require_admin

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["DEBUG"] = settings.debug
    CORS(app, origins=list(settings.cors_origins))
    banco.init_app(app)

    app.register_blueprint(home_routes(home_ctrl))
    app.register_blueprint(produto_routes(produto_ctrl, require_admin))
    app.register_blueprint(usuario_routes(usuario_ctrl, require_admin))
    app.register_blueprint(pedido_routes(pedido_ctrl, require_admin))
    app.register_blueprint(admin_routes(admin_ctrl, require_admin))
    register_error_handlers(app)
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = load_settings()
    app = create_app(settings)

    logger.info("Servidor iniciado em http://%s:%s", settings.host, settings.port)

    app.run(host=settings.host, port=settings.port, debug=settings.debug)
