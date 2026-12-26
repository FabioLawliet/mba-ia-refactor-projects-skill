// Composition root: cria as dependências e as conecta.
const express = require('express');
const config = require('./config');
const Database = require('./database/connection');
const { createSchema } = require('./database/schema');
const { seedDatabase } = require('./database/seed');
const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const PaymentGateway = require('./services/paymentGateway');
const CheckoutService = require('./services/checkoutService');
const ReportService = require('./services/reportService');
const UserService = require('./services/userService');
const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');
const createRoutes = require('./routes');
const errorHandler = require('./middlewares/errorHandler');

async function createApp({ databasePath, paymentGatewayKey }) {
  const db = await Database.open(databasePath);
  const models = {
    users: new UserModel(db),
    courses: new CourseModel(db),
    enrollments: new EnrollmentModel(db),
    payments: new PaymentModel(db),
    auditLogs: new AuditLogModel(db),
  };
  await createSchema(db);
  await seedDatabase(db, models);

  const paymentGateway = new PaymentGateway(paymentGatewayKey);
  const app = express();
  app.use(express.json());
  app.use('/api', createRoutes({
    checkout: new CheckoutController(new CheckoutService({ db, paymentGateway, ...models })),
    reports: new ReportController(new ReportService({ db, ...models })),
    users: new UserController(new UserService({ db, ...models })),
  }));
  app.use(errorHandler);
  return app;
}

async function start() {
  const app = await createApp(config);
  app.listen(config.port, config.host, () => {
    console.info(`LMS API rodando em http://${config.host}:${config.port}`);
  });
}

if (require.main === module) {
  start().catch((error) => {
    console.error('Falha ao iniciar a aplicação:', error);
    process.exit(1);
  });
}

module.exports = { createApp };
