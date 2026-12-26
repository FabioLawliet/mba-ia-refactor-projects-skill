from datetime import datetime

from flask import jsonify

API_VERSION = '1.0'


def index():
    return jsonify({'message': 'Task Manager API', 'version': API_VERSION}), 200


def health():
    return jsonify({'status': 'ok', 'timestamp': str(datetime.now())}), 200
