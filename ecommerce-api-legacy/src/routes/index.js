const { Router } = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createRoutes({ checkout, reports, users }) {
  const router = Router();
  router.post('/checkout', asyncHandler(checkout.create));
  // TODO: exigir administrador nas duas rotas abaixo (pendência AP-06 da auditoria).
  router.get('/admin/financial-report', asyncHandler(reports.financial));
  router.delete('/users/:id', asyncHandler(users.delete));
  return router;
}

module.exports = createRoutes;
