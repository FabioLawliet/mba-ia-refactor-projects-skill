CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"


def listar(db):
    return db.execute("SELECT * FROM produtos").fetchall()


def buscar_por_id(db, produto_id):
    return db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()


def buscar(db, termo=None, categoria=None, preco_min=None, preco_max=None):
    condicoes, parametros = [], []
    if termo:
        condicoes.append("(nome LIKE ? OR descricao LIKE ?)")
        parametros += [f"%{termo}%"] * 2
    if categoria:
        condicoes.append("categoria = ?")
        parametros.append(categoria)
    if preco_min:
        condicoes.append("preco >= ?")
        parametros.append(preco_min)
    if preco_max:
        condicoes.append("preco <= ?")
        parametros.append(preco_max)
    filtro = " WHERE " + " AND ".join(condicoes) if condicoes else ""
    return db.execute("SELECT * FROM produtos" + filtro, parametros).fetchall()


def criar(db, produto):
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
        "VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
        produto,
    )
    return cursor.lastrowid


def atualizar(db, produto_id, produto):
    cursor = db.execute(
        "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco, "
        "estoque = :estoque, categoria = :categoria WHERE id = :id",
        {**produto, "id": produto_id},
    )
    return cursor.rowcount > 0


def deletar(db, produto_id):
    return db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,)).rowcount > 0


def baixar_estoque(db, produto_id, quantidade):
    """Baixa o estoque somente se houver saldo. Devolve False se não houver."""
    cursor = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount > 0
