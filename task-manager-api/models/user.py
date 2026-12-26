import hashlib
import hmac

from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from errors import ConflictError
from models.base import CrudMixin
from models.task import STATUS_DONE, Task
from utils.helpers import utcnow

DEFAULT_ROLE = 'user'
VALID_ROLES = (DEFAULT_ROLE, 'admin', 'manager')


class User(CrudMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_ROLE)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        if self.has_legacy_password:
            return hmac.compare_digest(self.password, hashlib.md5(password.encode()).hexdigest())
        return check_password_hash(self.password, password)

    @property
    def has_legacy_password(self):
        """Versões antigas gravavam MD5; esses hashes são trocados no próximo login."""
        return ':' not in self.password

    def save(self):
        """Dois cadastros simultâneos passam pela checagem do controller; o banco decide."""
        try:
            super().save()
        except IntegrityError as error:
            db.session.rollback()
            raise ConflictError('Email já cadastrado') from error

    def delete(self):
        """Remove o usuário e suas tasks na mesma transação."""
        for task in list(self.tasks):
            db.session.delete(task)
        super().delete()

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalar(select(cls).where(cls.email == email))

    @classmethod
    def list_with_task_counts(cls):
        """Tuplas (usuário, total de tasks, tasks concluídas)."""
        completed = func.count(case((Task.status == STATUS_DONE, 1)))
        query = select(cls, func.count(Task.id), completed).outerjoin(Task).group_by(cls.id).order_by(cls.id)
        return db.session.execute(query).all()
