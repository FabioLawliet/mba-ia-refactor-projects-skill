STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, "enviado", "entregue", STATUS_CANCELADO)


def criar(db, usuario_id, total, itens):
    pedido_id = db.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)", (usuario_id, STATUS_PENDENTE, total)
    ).lastrowid
    db.executemany(
        "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
        [(pedido_id, item["produto_id"], item["quantidade"], item["preco_unitario"]) for item in itens],
    )
    return pedido_id


def listar(db, usuario_id=None):
    """Devolve pares (pedido, itens) usando duas queries, qualquer que seja o volume."""
    filtro, parametros = ("", ()) if usuario_id is None else (" WHERE p.usuario_id = ?", (usuario_id,))
    pedidos = db.execute("SELECT p.* FROM pedidos p" + filtro + " ORDER BY p.id", parametros).fetchall()
    itens = db.execute(
        "SELECT i.*, pr.nome AS produto_nome FROM itens_pedido i "
        "JOIN pedidos p ON p.id = i.pedido_id LEFT JOIN produtos pr ON pr.id = i.produto_id"
        + filtro + " ORDER BY i.id",
        parametros,
    )
    itens_por_pedido = {}
    for item in itens:
        itens_por_pedido.setdefault(item["pedido_id"], []).append(item)
    return [(pedido, itens_por_pedido.get(pedido["id"], [])) for pedido in pedidos]


def atualizar_status(db, pedido_id, status):
    return db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id)).rowcount > 0


def resumo_de_vendas(db):
    return db.execute(
        "SELECT COUNT(*) AS total_pedidos, COALESCE(SUM(total), 0) AS faturamento, "
        "COALESCE(SUM(status = ?), 0) AS pendentes, COALESCE(SUM(status = ?), 0) AS aprovados, "
        "COALESCE(SUM(status = ?), 0) AS cancelados FROM pedidos",
        (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO),
    ).fetchone()
