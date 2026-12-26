from flask import jsonify

from errors import NotFoundError
from models import User
from services import report_service


def summary():
    return jsonify(report_service.summary()), 200


def user_report(user_id):
    user = User.find(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')
    return jsonify({
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': report_service.user_statistics(user_id),
    }), 200
