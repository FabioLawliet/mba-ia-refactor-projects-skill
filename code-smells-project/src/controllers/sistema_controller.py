import logging
import sqlite3

from flask import jsonify, request

from src.controllers.validators import validar_consulta
from src.database.connection import get_db
from src.errors import ValidationError
from src.models import sistema_model

VERSAO = "1.0.0"
logger = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": VERSAO,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health():
    contagens = sistema_model.contar_registros(get_db())
    return jsonify({"status": "ok", "database": "connected", "counts": contagens, "versao": VERSAO}), 200


def resetar_banco():
    with get_db() as db:
        sistema_model.apagar_tudo(db)
    logger.warning("Banco de dados resetado")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_consulta():
    sql = validar_consulta(request.get_json())
    try:
        linhas = sistema_model.consultar(get_db(), sql)
    except sqlite3.Error as erro:
        raise ValidationError(f"Consulta inválida: {erro}") from erro
    return jsonify({"dados": [dict(linha) for linha in linhas], "sucesso": True}), 200
