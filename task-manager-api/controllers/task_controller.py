import logging

from flask import jsonify, request

from controllers.validators import validate_integer_filter, validate_new_task, validate_task_changes
from errors import NotFoundError
from models import Category, Task, User
from services import report_service
from utils.helpers import utcnow
from views.serializers import serialize_task, serialize_task_detail, serialize_task_listing

logger = logging.getLogger(__name__)


def _find_task(task_id):
    task = Task.find(task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')
    return task


def _check_relations(data):
    if data.get('user_id') and User.find(data['user_id']) is None:
        raise NotFoundError('Usuário não encontrado')
    if data.get('category_id') and Category.find(data['category_id']) is None:
        raise NotFoundError('Categoria não encontrada')


def list_tasks():
    return jsonify([serialize_task_listing(task) for task in Task.list_with_relations()]), 200


def get_task(task_id):
    return jsonify(serialize_task_detail(_find_task(task_id))), 200


def create_task():
    data = validate_new_task(request.get_json())
    _check_relations(data)
    task = Task(**data)
    task.save()
    logger.info('Task %s criada', task.id)
    return jsonify(serialize_task(task)), 201


def update_task(task_id):
    task = _find_task(task_id)
    changes = validate_task_changes(request.get_json())
    _check_relations(changes)
    for field, value in changes.items():
        setattr(task, field, value)
    task.updated_at = utcnow()  # toda edição conta, mesmo sem valor novo
    task.save()
    logger.info('Task %s atualizada', task.id)
    return jsonify(serialize_task(task)), 200


def delete_task(task_id):
    _find_task(task_id).delete()
    logger.info('Task %s deletada', task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    tasks = Task.search(
        text=request.args.get('q'),
        status=request.args.get('status'),
        priority=validate_integer_filter(request.args.get('priority'), 'priority'),
        user_id=validate_integer_filter(request.args.get('user_id'), 'user_id'),
    )
    return jsonify([serialize_task(task) for task in tasks]), 200


def task_stats():
    return jsonify(report_service.task_stats()), 200
