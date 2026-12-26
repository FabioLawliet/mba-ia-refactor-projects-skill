const { NotFoundError } = require('../utils/errors');

class UserService {
  constructor({ db, users, enrollments, payments }) {
    Object.assign(this, { db, users, enrollments, payments });
  }

  /** Remove o usuário e tudo o que depende dele, sem deixar registros órfãos. */
  deleteUser(userId) {
    return this.db.transaction(async () => {
      await this.payments.deleteByUser(userId);
      await this.enrollments.deleteByUser(userId);
      const { changes } = await this.users.delete(userId);
      if (changes === 0) throw new NotFoundError('Usuário não encontrado');
    });
  }
}

module.exports = UserService;
