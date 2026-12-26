from flask import jsonify, request

from src.controllers.validators import validar_preco_da_busca, validar_produto
from src.database.connection import get_db
from src.errors import NotFoundError
from src.models import produto_model
from src.views.serializers import serializar_produto


def _exigir_produto(db, produto_id, **detalhes):
    produto = produto_model.buscar_por_id(db, produto_id)
    if produto is None:
        raise NotFoundError("Produto não encontrado", **detalhes)
    return produto


def listar():
    produtos = [serializar_produto(produto) for produto in produto_model.listar(get_db())]
    return jsonify({"dados": produtos, "sucesso": True}), 200


def buscar_por_id(produto_id):
    produto = _exigir_produto(get_db(), produto_id, sucesso=False)
    return jsonify({"dados": serializar_produto(produto), "sucesso": True}), 200


def buscar():
    encontrados = produto_model.buscar(
        get_db(),
        termo=request.args.get("q"),
        categoria=request.args.get("categoria"),
        preco_min=validar_preco_da_busca(request.args.get("preco_min"), "preco_min"),
        preco_max=validar_preco_da_busca(request.args.get("preco_max"), "preco_max"),
    )
    produtos = [serializar_produto(produto) for produto in encontrados]
    return jsonify({"dados": produtos, "total": len(produtos), "sucesso": True}), 200


def criar():
    produto = validar_produto(request.get_json())
    with get_db() as db:
        produto_id = produto_model.criar(db, produto)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar(produto_id):
    dados = request.get_json()
    with get_db() as db:
        _exigir_produto(db, produto_id)
        produto_model.atualizar(db, produto_id, validar_produto(dados))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar(produto_id):
    with get_db() as db:
        if not produto_model.deletar(db, produto_id):
            raise NotFoundError("Produto não encontrado")
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
