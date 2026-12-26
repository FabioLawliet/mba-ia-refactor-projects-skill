from sqlalchemy import func, select

from database import db
from models.base import CrudMixin
from models.task import Task
from utils.helpers import utcnow

DEFAULT_COLOR = '#000000'


class Category(CrudMixin, db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_COLOR)
    created_at = db.Column(db.DateTime, default=utcnow)

    @classmethod
    def count(cls):
        return db.session.scalar(select(func.count(cls.id)))

    @classmethod
    def list_with_task_count(cls):
        query = select(cls, func.count(Task.id)).outerjoin(Task).group_by(cls.id).order_by(cls.id)
        return db.session.execute(query).all()
