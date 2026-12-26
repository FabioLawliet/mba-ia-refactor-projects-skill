import sqlite3

from flask import current_app, g

from src.database.schema import create_schema
from src.database.seed import seed_database
from src.models import usuario_model


def connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def get_db():
    """Conexão da requisição atual, fechada automaticamente ao final dela."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_database(app):
    app.teardown_appcontext(close_db)
    db = connect(app.config["DATABASE_PATH"])
    try:
        with db:
            create_schema(db)
            if app.config["SEED_DATABASE"]:
                seed_database(db)
            usuario_model.migrar_senhas_em_texto_puro(db)
    finally:
        db.close()
