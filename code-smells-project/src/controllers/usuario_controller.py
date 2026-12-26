import logging

from flask import jsonify, request

from src.controllers.validators import validar_login, validar_usuario
from src.database.connection import get_db
from src.errors import ConflictError, NotFoundError, UnauthorizedError
from src.models import usuario_model
from src.views.serializers import serializar_usuario, serializar_usuario_logado

logger = logging.getLogger(__name__)


def listar():
    usuarios = [serializar_usuario(usuario) for usuario in usuario_model.listar(get_db())]
    return jsonify({"dados": usuarios, "sucesso": True}), 200


def buscar_por_id(usuario_id):
    usuario = usuario_model.buscar_por_id(get_db(), usuario_id)
    if usuario is None:
        raise NotFoundError("Usuário não encontrado")
    return jsonify({"dados": serializar_usuario(usuario), "sucesso": True}), 200


def criar():
    nome, email, senha = validar_usuario(request.get_json())
    with get_db() as db:
        usuario_id = usuario_model.criar(db, nome, email, senha)
    if usuario_id is None:
        raise ConflictError("Email já cadastrado")
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    email, senha = validar_login(request.get_json())
    usuario = usuario_model.autenticar(get_db(), email, senha)
    if usuario is None:
        logger.warning("Tentativa de login recusada")
        raise UnauthorizedError("Email ou senha inválidos", sucesso=False)
    logger.info("Login do usuário %s", usuario["id"])
    return jsonify({"dados": serializar_usuario_logado(usuario), "sucesso": True, "mensagem": "Login OK"}), 200
