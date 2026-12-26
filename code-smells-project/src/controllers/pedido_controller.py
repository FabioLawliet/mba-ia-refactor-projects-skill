from flask import jsonify, request

from src.controllers.validators import validar_pedido, validar_status
from src.database.connection import get_db
from src.models import pedido_model
from src.services import pedido_service, relatorio_service
from src.views.serializers import serializar_pedido


def criar():
    usuario_id, itens = validar_pedido(request.get_json())
    pedido = pedido_service.criar_pedido(get_db(), usuario_id, itens)
    return jsonify({"dados": pedido, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar(usuario_id=None):
    pedidos = [serializar_pedido(pedido, itens) for pedido, itens in pedido_model.listar(get_db(), usuario_id)]
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def atualizar_status(pedido_id):
    pedido_service.atualizar_status(get_db(), pedido_id, validar_status(request.get_json()))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_de_vendas():
    return jsonify({"dados": relatorio_service.relatorio_de_vendas(get_db()), "sucesso": True}), 200
