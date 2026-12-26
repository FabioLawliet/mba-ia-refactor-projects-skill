import hmac
from functools import wraps

from flask import current_app, request

from src.errors import ForbiddenError


def require_admin(controller):
    """Exige o cabeçalho X-Admin-Token. Sem ADMIN_TOKEN configurado, ninguém passa."""

    @wraps(controller)
    def wrapper(*args, **kwargs):
        esperado = current_app.config["ADMIN_TOKEN"]
        recebido = request.headers.get("X-Admin-Token", "")
        if not esperado or not hmac.compare_digest(recebido.encode(), esperado.encode()):
            raise ForbiddenError("Acesso negado")
        return controller(*args, **kwargs)

    return wrapper
