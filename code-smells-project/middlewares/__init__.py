from middlewares.auth import AdminAuth
from middlewares.error_handler import register_error_handlers

__all__ = ["AdminAuth", "register_error_handlers"]
