"""Composition root: monta configuração, banco, rotas e middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import load_settings
from src.database.connection import init_database
from src.middlewares.error_handler import register_error_handlers
from src.views.converters import IdConverter
from src.views.routes import register_routes


def create_app():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    app = Flask(__name__)
    app.config.update(load_settings())
    CORS(app, origins=app.config["CORS_ORIGINS"])
    init_database(app)
    app.url_map.converters["int"] = IdConverter
    register_routes(app)
    register_error_handlers(app)
    return app
