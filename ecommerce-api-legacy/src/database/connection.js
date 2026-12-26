const sqlite3 = require('sqlite3');

/** Interface em Promises sobre o driver sqlite3, que usa callbacks. */
class Database {
  constructor(driver) {
    this.driver = driver;
    this.lastTransaction = Promise.resolve();
  }

  static open(path) {
    return new Promise((resolve, reject) => {
      const driver = new sqlite3.Database(path, (error) => (error ? reject(error) : resolve(new Database(driver))));
    });
  }

  run(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.driver.run(sql, params, function onRun(error) {
        if (error) reject(error);
        else resolve({ lastId: this.lastID, changes: this.changes });
      });
    });
  }

  get(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.driver.get(sql, params, (error, row) => (error ? reject(error) : resolve(row)));
    });
  }

  all(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.driver.all(sql, params, (error, rows) => (error ? reject(error) : resolve(rows)));
    });
  }

  /**
   * Executa `work` em uma transação. A conexão é única, então as transações
   * entram em fila para que requisições simultâneas não se misturem.
   */
  transaction(work) {
    const result = this.lastTransaction.then(async () => {
      await this.run('BEGIN');
      try {
        const value = await work();
        await this.run('COMMIT');
        return value;
      } catch (error) {
        await this.run('ROLLBACK');
        throw error;
      }
    });
    this.lastTransaction = result.catch(() => {});
    return result;
  }
}

module.exports = Database;
