const { STATUS_CODES } = require('http');
const { AppError } = require('../utils/errors');

// O Express reconhece middlewares de erro pelos quatro parâmetros.
module.exports = (error, req, res, next) => {
  if (res.headersSent) return next(error);
  if (error instanceof AppError) return res.status(error.status).send(error.message);
  if (error.status >= 400 && error.status < 500) { // ex.: JSON malformado no express.json()
    return res.status(error.status).send(STATUS_CODES[error.status]);
  }
  console.error(error);
  return res.status(500).send('Erro interno');
};
