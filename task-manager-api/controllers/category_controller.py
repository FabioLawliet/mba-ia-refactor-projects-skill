from flask import jsonify, request

from controllers.validators import validate_category_changes, validate_new_category
from errors import NotFoundError
from models import Category
from views.serializers import serialize_category


def _find_category(category_id):
    category = Category.find(category_id)
    if category is None:
        raise NotFoundError('Categoria não encontrada')
    return category


def list_categories():
    categories = Category.list_with_task_count()
    return jsonify([{**serialize_category(category), 'task_count': total} for category, total in categories]), 200


def create_category():
    category = Category(**validate_new_category(request.get_json()))
    category.save()
    return jsonify(serialize_category(category)), 201


def update_category(category_id):
    category = _find_category(category_id)
    for field, value in validate_category_changes(request.get_json()).items():
        setattr(category, field, value)
    category.save()
    return jsonify(serialize_category(category)), 200


def delete_category(category_id):
    _find_category(category_id).delete()
    return jsonify({'message': 'Categoria deletada'}), 200
