import logging

from flask import jsonify, request

from controllers.validators import validate_login, validate_new_user, validate_user_changes
from errors import ConflictError, NotFoundError
from models import Task, User
from services import auth_service
from views.serializers import serialize_task, serialize_user, serialize_user_task

logger = logging.getLogger(__name__)


def _find_user(user_id):
    user = User.find(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')
    return user


def _check_email_available(email, user_id=None):
    existing = User.find_by_email(email)
    if existing is not None and existing.id != user_id:
        raise ConflictError('Email já cadastrado')


def list_users():
    users = User.list_with_task_counts()
    return jsonify([{**serialize_user(user), 'task_count': total} for user, total, _completed in users]), 200


def get_user(user_id):
    user = _find_user(user_id)
    tasks = [serialize_task(task) for task in Task.list_by_user(user_id)]
    return jsonify({**serialize_user(user), 'tasks': tasks}), 200


def create_user():
    data = validate_new_user(request.get_json())
    _check_email_available(data['email'])
    password = data.pop('password')
    user = User(**data)
    user.set_password(password)
    user.save()
    logger.info('Usuário %s criado', user.id)
    return jsonify(serialize_user(user)), 201


def update_user(user_id):
    user = _find_user(user_id)
    changes = validate_user_changes(request.get_json())
    if 'email' in changes:
        _check_email_available(changes['email'], user_id)
    if 'password' in changes:
        user.set_password(changes.pop('password'))
    for field, value in changes.items():
        setattr(user, field, value)
    user.save()
    return jsonify(serialize_user(user)), 200


def delete_user(user_id):
    _find_user(user_id).delete()
    logger.info('Usuário %s deletado', user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def list_user_tasks(user_id):
    _find_user(user_id)
    return jsonify([serialize_user_task(task) for task in Task.list_by_user(user_id)]), 200


def login():
    user = auth_service.authenticate(*validate_login(request.get_json()))
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': serialize_user(user),
        'token': auth_service.issue_token(user),
    }), 200
