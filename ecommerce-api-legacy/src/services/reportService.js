const { PAYMENT_STATUS } = require('../models/paymentModel');

class ReportService {
  constructor({ db, courses }) {
    Object.assign(this, { db, courses });
  }

  async financialReport() {
    // Entra na fila de transações para não ler um checkout gravado pela metade.
    const rows = await this.db.transaction(() => this.courses.listWithEnrollments());
    const reportByCourse = new Map();
    for (const row of rows) {
      if (!reportByCourse.has(row.course_id)) {
        reportByCourse.set(row.course_id, { course: row.title, revenue: 0, students: [] });
      }
      if (row.enrollment_id === null) continue;
      const report = reportByCourse.get(row.course_id);
      if (row.status === PAYMENT_STATUS.PAID) report.revenue += row.amount;
      report.students.push({ student: row.student ?? 'Unknown', paid: row.amount ?? 0 });
    }
    return [...reportByCourse.values()];
  }
}

module.exports = ReportService;
