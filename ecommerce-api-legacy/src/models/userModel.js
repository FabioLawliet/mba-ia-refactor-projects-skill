class UserModel {
  constructor(db) {
    this.db = db;
  }

  findByEmail(email) {
    return this.db.get('SELECT id FROM users WHERE email = ?', [email]);
  }

  /** `password` já deve vir com hash. */
  async create({ name, email, password }) {
    const { lastId } = await this.db.run(
      'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
      [name, email, password],
    );
    return lastId;
  }

  delete(id) {
    return this.db.run('DELETE FROM users WHERE id = ?', [id]);
  }
}

module.exports = UserModel;
