from database import db


class CrudMixin:
    @classmethod
    def find(cls, record_id):
        return db.session.get(cls, record_id)

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()
