/** O Express 4 não captura rejeições de handlers async: encaminha-as ao errorHandler. */
module.exports = (handler) => (req, res, next) => handler(req, res, next).catch(next);
