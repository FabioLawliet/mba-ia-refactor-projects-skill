"""Operações sobre o banco como um todo (health check e administração)."""
TABELAS = ("itens_pedido", "pedidos", "produtos", "usuarios")


def contar_registros(db):
    return {
        tabela: db.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
        for tabela in ("produtos", "usuarios", "pedidos")
    }


def apagar_tudo(db):
    for tabela in TABELAS:
        db.execute(f"DELETE FROM {tabela}")


def consultar(db, sql):
    """Executa SQL arbitrário com escrita bloqueada pelo próprio SQLite."""
    db.execute("PRAGMA query_only = ON")
    try:
        return db.execute(sql).fetchall()
    finally:
        db.execute("PRAGMA query_only = OFF")
