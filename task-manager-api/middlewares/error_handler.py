from flask import jsonify
from werkzeug.exceptions import BadRequest, InternalServerError, UnsupportedMediaType

from errors import AppError


def register_error_handlers(app):
    # O Flask-SQLAlchemy descarta a sessão ao fim da requisição, o que desfaz
    # qualquer escrita não confirmada; por isso não há rollback aqui.
    @app.errorhandler(AppError)
    def handle_domain_error(error):
        return jsonify({'error': str(error)}), error.status

    @app.errorhandler(BadRequest)
    @app.errorhandler(UnsupportedMediaType)
    def handle_invalid_body(error):
        return jsonify({'error': 'O corpo da requisição deve ser um JSON válido'}), error.code

    @app.errorhandler(InternalServerError)
    def handle_unexpected_error(_error):
        # O Flask já registra o stack trace no log antes de chegar aqui.
        return jsonify({'error': 'Erro interno'}), 500
