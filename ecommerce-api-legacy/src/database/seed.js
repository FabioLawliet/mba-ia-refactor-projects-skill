const { PAYMENT_STATUS } = require('../models/paymentModel');
const { hashPassword } = require('../utils/password');

/** Dados de exemplo, inseridos apenas em um banco vazio. */
async function seedDatabase(db, { users, courses, enrollments, payments }) {
  if (await courses.count() > 0) return;
  const password = await hashPassword('123');
  await db.transaction(async () => {
    const userId = await users.create({ name: 'Leonan', email: 'leonan@fullcycle.com.br', password });
    const price = 997;
    const courseId = await courses.create({ title: 'Clean Architecture', price });
    await courses.create({ title: 'Docker', price: 497 });
    const enrollmentId = await enrollments.create({ userId, courseId });
    await payments.create({ enrollmentId, amount: price, status: PAYMENT_STATUS.PAID });
  });
}

module.exports = { seedDatabase };
