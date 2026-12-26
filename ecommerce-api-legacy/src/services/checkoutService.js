const { NotFoundError, PaymentDeniedError } = require('../utils/errors');
const { hashPassword, randomPassword } = require('../utils/password');
const { PAYMENT_STATUS } = require('../models/paymentModel');

class CheckoutService {
  constructor({ db, paymentGateway, users, courses, enrollments, payments, auditLogs }) {
    Object.assign(this, { db, paymentGateway, users, courses, enrollments, payments, auditLogs });
  }

  /** Devolve o id da matrícula. Nada é gravado se o pagamento for recusado. */
  async checkout({ name, email, password, courseId, cardNumber }) {
    const course = await this.courses.findActiveById(courseId);
    if (!course) throw new NotFoundError('Curso não encontrado');

    const status = await this.paymentGateway.charge({ cardNumber, amount: course.price });
    if (status !== PAYMENT_STATUS.PAID) throw new PaymentDeniedError('Pagamento recusado');

    return this.db.transaction(async () => {
      const userId = await this.findOrCreateUser({ name, email, password });
      const enrollmentId = await this.enrollments.create({ userId, courseId: course.id });
      await this.payments.create({ enrollmentId, amount: course.price, status });
      await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`);
      return enrollmentId;
    });
  }

  async findOrCreateUser({ name, email, password }) {
    const user = await this.users.findByEmail(email);
    if (user) return user.id;
    return this.users.create({ name, email, password: await hashPassword(password || randomPassword()) });
  }
}

module.exports = CheckoutService;
