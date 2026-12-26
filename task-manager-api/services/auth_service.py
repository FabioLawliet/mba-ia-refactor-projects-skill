from flask import current_app
from itsdangerous import URLSafeTimedSerializer

from errors import ForbiddenError, UnauthorizedError
from models import User

TOKEN_SALT = 'login'


def authenticate(email, password):
    user = User.find_by_email(email)
    if user is None or not user.check_password(password):
        raise UnauthorizedError('Credenciais inválidas')
    if not user.active:
        raise ForbiddenError('Usuário inativo')
    if user.has_legacy_password:
        user.set_password(password)
        user.save()
    return user


def issue_token(user):
    """Token assinado com data de emissão; a validade é definida por quem o verifica (max_age)."""
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=TOKEN_SALT).dumps({'user_id': user.id})
