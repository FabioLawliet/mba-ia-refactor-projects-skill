
from flask import jsonify
from werkzeug.exceptions import BadRequest, InternalServerError, UnsupportedMediaType

from src.errors import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def tratar_erro_de_dominio(erro):
        return jsonify({"erro": erro.mensagem, **erro.detalhes}), erro.status

    @app.errorhandler(BadRequest)
    @app.errorhandler(UnsupportedMediaType)
    def tratar_corpo_invalido(erro):
        return jsonify({"erro": "O corpo da requisição deve ser um JSON válido"}), erro.code

    @app.errorhandler(InternalServerError)
    def tratar_erro_inesperado(_erro):
        # O Flask já registra o stack trace no log antes de chegar aqui.
        return jsonify({"erro": "Erro interno do servidor"}), 500
