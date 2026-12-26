"""Composition root e ponto de entrada: `python app.py`."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import load_settings
from database import db
from middlewares.error_handler import register_error_handlers
from routes import BLUEPRINTS
from routes.converters import IdConverter


def create_app():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    app = Flask(__name__)
    app.config.update(load_settings())
    CORS(app, origins=app.config['CORS_ORIGINS'])
    db.init_app(app)
    app.url_map.converters['int'] = IdConverter
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    return app


app = create_app()

if __name__ == '__main__':
    app.run(host=app.config['HOST'], port=app.config['PORT'], debug=app.config['DEBUG'])
