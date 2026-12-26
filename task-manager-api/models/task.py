from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload

from database import db
from models.base import CrudMixin
from utils.helpers import utcnow

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
VALID_STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
CLOSED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)

# Do mais urgente (1) ao menos urgente (5).
PRIORITY_NAMES = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_MAX = 2


class Task(CrudMixin, db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def is_overdue(self):
        return self.due_date is not None and self.due_date < utcnow() and self.status not in CLOSED_STATUSES

    @classmethod
    def list_with_relations(cls):
        query = select(cls).options(joinedload(cls.user), joinedload(cls.category)).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def list_by_user(cls, user_id):
        return db.session.scalars(select(cls).where(cls.user_id == user_id).order_by(cls.id)).all()

    @classmethod
    def list_overdue(cls):
        query = select(cls).where(cls.due_date < utcnow(), cls.status.not_in(CLOSED_STATUSES)).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = select(cls).order_by(cls.id)
        if text:
            query = query.where(or_(cls.title.like(f'%{text}%'), cls.description.like(f'%{text}%')))
        if status:
            query = query.where(cls.status == status)
        if priority is not None:
            query = query.where(cls.priority == priority)
        if user_id is not None:
            query = query.where(cls.user_id == user_id)
        return db.session.scalars(query).all()

    @classmethod
    def count_by(cls, column):
        """Dicionário {valor da coluna: quantidade de tasks}."""
        return dict(db.session.execute(select(column, func.count()).group_by(column)).all())

    @classmethod
    def count_where(cls, *conditions):
        return db.session.scalar(select(func.count(cls.id)).where(*conditions))
