from werkzeug.security import check_password_hash, generate_password_hash

PREFIXOS_DE_HASH = ("scrypt:", "pbkdf2:")


def listar(db):
    return db.execute("SELECT * FROM usuarios").fetchall()


def buscar_por_id(db, usuario_id):
    return db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()


def criar(db, nome, email, senha, tipo="cliente"):
    """Devolve o id criado, ou None se o e-mail já estiver em uso.

    A checagem faz parte do INSERT para valer também com cadastros simultâneos. Um índice
    UNIQUE não serve: bancos antigos podem ter e-mails repetidos.
    """
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) SELECT ?, ?, ?, ? "
        "WHERE NOT EXISTS (SELECT 1 FROM usuarios WHERE email = ?)",
        (nome, email, generate_password_hash(senha), tipo, email),
    )
    return cursor.lastrowid if cursor.rowcount > 0 else None


def autenticar(db, email, senha):
    # Bancos antigos podem ter o mesmo e-mail em mais de um cadastro.
    for usuario in db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)):
        if check_password_hash(usuario["senha"], senha):
            return usuario
    return None


def migrar_senhas_em_texto_puro(db):
    """Converte senhas gravadas por versões antigas, que não usavam hash."""
    for usuario in listar(db):
        senha = usuario["senha"]
        if senha and not senha.startswith(PREFIXOS_DE_HASH):
            db.execute(
                "UPDATE usuarios SET senha = ? WHERE id = ?", (generate_password_hash(senha), usuario["id"])
            )
