"""Validação de entrada. As mensagens fazem parte do contrato da API."""
import re
from datetime import datetime

from errors import ValidationError
from models.category import DEFAULT_COLOR
from models.task import DEFAULT_PRIORITY, PRIORITY_NAMES, STATUS_PENDING, VALID_STATUSES
from models.user import DEFAULT_ROLE, VALID_ROLES

MIN_TITLE_LENGTH, MAX_TITLE_LENGTH = 3, 200
MIN_PASSWORD_LENGTH = 4
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')
DATE_FORMAT = '%Y-%m-%d'
MAX_INTEGER = 2**63 - 1  # limite do SQLite


def _require_object(data, allow_empty=False):
    if not isinstance(data, dict) or not (data or allow_empty):
        raise ValidationError('Dados inválidos')


def _require_text(data, *fields, nullable=()):
    for field in fields:
        value = data.get(field, '')
        if not isinstance(value, str) and not (value is None and field in nullable):
            raise ValidationError(f'Campo {field} deve ser texto')


def _to_integer(value):
    """Aceita também "2" e 2.0, como a API sempre aceitou. Devolve None se não for um inteiro válido."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    if isinstance(value, float) and not value.is_integer():
        return None
    try:
        number = int(value)
    except ValueError:
        return None
    return number if abs(number) <= MAX_INTEGER else None


def _to_reference(value, field):
    """ID opcional de outro registro: vazio significa sem vínculo."""
    if value is None or value == '':
        return None
    number = _to_integer(value)
    if number is None:
        raise ValidationError(f'Campo {field} deve ser um número inteiro')
    return number


def _check_task_fields(data):
    """Regras comuns à criação e à atualização. Devolve os dados com os números convertidos."""
    _require_text(data, 'title', 'description', nullable=('description',))
    if 'title' in data and len(data['title']) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if 'title' in data and len(data['title']) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    if 'status' in data and data['status'] not in VALID_STATUSES:
        raise ValidationError('Status inválido')
    checked = dict(data)
    if 'priority' in data:
        priority = None if isinstance(data['priority'], str) else _to_integer(data['priority'])
        if priority not in PRIORITY_NAMES:
            raise ValidationError('Prioridade deve ser entre 1 e 5')
        checked['priority'] = priority
    for field in ('user_id', 'category_id'):
        if field in data:
            checked[field] = _to_reference(data[field], field)
    return checked


def _parse_due_date(value, error_message):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError(error_message) from None


def _parse_tags(tags):
    if isinstance(tags, list) and all(isinstance(tag, str) for tag in tags):
        return ','.join(tags)
    if tags is None or isinstance(tags, str):
        return tags
    raise ValidationError('Tags devem ser texto ou lista de textos')


def validate_new_task(data):
    _require_object(data)
    if not data.get('title'):
        raise ValidationError('Título é obrigatório')
    data = _check_task_fields(data)
    return {
        'title': data['title'],
        'description': data.get('description', ''),
        'status': data.get('status', STATUS_PENDING),
        'priority': data.get('priority', DEFAULT_PRIORITY),
        'user_id': data.get('user_id'),
        'category_id': data.get('category_id'),
        'due_date': _parse_due_date(data.get('due_date'), 'Formato de data inválido. Use YYYY-MM-DD'),
        'tags': _parse_tags(data.get('tags')) or None,
    }


def validate_task_changes(data):
    _require_object(data)
    data = _check_task_fields(data)
    editable = ('title', 'description', 'status', 'priority', 'user_id', 'category_id')
    changes = {field: data[field] for field in editable if field in data}
    if 'due_date' in data:
        changes['due_date'] = _parse_due_date(data['due_date'], 'Formato de data inválido')
    if 'tags' in data:
        changes['tags'] = _parse_tags(data['tags'])
    return changes


def validate_integer_filter(value, field):
    if not value:
        return None
    number = _to_integer(value)
    if number is None:
        raise ValidationError(f'Parâmetro {field} deve ser um número inteiro')
    return number


def _check_user_fields(data, short_password_message):
    _require_text(data, 'name', 'email', 'password')
    if 'email' in data and not EMAIL_PATTERN.match(data['email']):
        raise ValidationError('Email inválido')
    if 'password' in data and len(data['password']) < MIN_PASSWORD_LENGTH:
        raise ValidationError(short_password_message)
    if 'role' in data and data['role'] not in VALID_ROLES:
        raise ValidationError('Role inválido')
    if 'active' in data and data['active'] not in (True, False):  # inclui 0 e 1
        raise ValidationError('Campo active deve ser verdadeiro ou falso')


def validate_new_user(data):
    _require_object(data)
    for field, message in (
        ('name', 'Nome é obrigatório'), ('email', 'Email é obrigatório'), ('password', 'Senha é obrigatória'),
    ):
        if not data.get(field):
            raise ValidationError(message)
    _check_user_fields(data, f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')
    return {
        'name': data['name'],
        'email': data['email'],
        'password': data['password'],
        'role': data.get('role', DEFAULT_ROLE),
    }


def validate_user_changes(data):
    _require_object(data)
    if 'name' in data and not data['name']:
        raise ValidationError('Nome é obrigatório')
    _check_user_fields(data, 'Senha muito curta')
    changes = {field: data[field] for field in ('name', 'email', 'password', 'role') if field in data}
    if 'active' in data:
        changes['active'] = bool(data['active'])
    return changes


def validate_login(data):
    _require_object(data)
    if not data.get('email') or not data.get('password'):
        raise ValidationError('Email e senha são obrigatórios')
    _require_text(data, 'email', 'password')
    return data['email'], data['password']


def validate_new_category(data):
    _require_object(data)
    if not data.get('name'):
        raise ValidationError('Nome é obrigatório')
    _require_text(data, 'name', 'description', 'color', nullable=('description',))
    return {
        'name': data['name'],
        'description': data.get('description', ''),
        'color': data.get('color', DEFAULT_COLOR),
    }


def validate_category_changes(data):
    _require_object(data, allow_empty=True)
    if 'name' in data and not data['name']:
        raise ValidationError('Nome é obrigatório')
    _require_text(data, 'name', 'description', 'color', nullable=('description',))
    return {field: data[field] for field in ('name', 'description', 'color') if field in data}
