"""Formato público de cada entidade: só o que está listado aqui sai na resposta."""


def _campos(registro, nomes):
    return {nome: registro[nome] for nome in nomes}


def serializar_produto(produto):
    return _campos(produto, ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em"))


def serializar_usuario(usuario):
    return _campos(usuario, ("id", "nome", "email", "tipo", "criado_em"))


def serializar_usuario_logado(usuario):
    return _campos(usuario, ("id", "nome", "email", "tipo"))


def serializar_pedido(pedido, itens):
    return {
        **_campos(pedido, ("id", "usuario_id", "status", "total", "criado_em")),
        "itens": [
            {
                **_campos(item, ("produto_id", "quantidade", "preco_unitario")),
                "produto_nome": item["produto_nome"] or "Desconhecido",
            }
            for item in itens
        ],
    }
