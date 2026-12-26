from src.errors import NotFoundError, ValidationError
from src.models import pedido_model, produto_model, usuario_model
from src.services import notificacao_service


def criar_pedido(db, usuario_id, itens):
    with db:  # qualquer erro desfaz o pedido e as baixas de estoque
        if usuario_model.buscar_por_id(db, usuario_id) is None:
            raise ValidationError("Usuário não encontrado", sucesso=False)
        total = 0
        itens_com_preco = []
        for item in itens:
            produto_id, quantidade = item["produto_id"], item["quantidade"]
            produto = produto_model.buscar_por_id(db, produto_id)
            if produto is None:
                raise ValidationError(f"Produto {produto_id} não encontrado", sucesso=False)
            if not produto_model.baixar_estoque(db, produto_id, quantidade):
                raise ValidationError(f"Estoque insuficiente para {produto['nome']}", sucesso=False)
            total += produto["preco"] * quantidade
            itens_com_preco.append({**item, "preco_unitario": produto["preco"]})
        pedido_id = pedido_model.criar(db, usuario_id, total, itens_com_preco)
    notificacao_service.pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(db, pedido_id, status):
    with db:
        if not pedido_model.atualizar_status(db, pedido_id, status):
            raise NotFoundError("Pedido não encontrado")
    notificacao_service.status_alterado(pedido_id, status)
