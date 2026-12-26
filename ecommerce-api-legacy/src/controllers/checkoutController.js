const { ValidationError } = require('../utils/errors');

// Nome e e-mail numéricos sempre foram aceitos; os demais tipos, não.
const toText = (value) => (typeof value === 'number' ? String(value) : value);
const isText = (value) => typeof value === 'string' && value !== '';

/** Traduz os nomes abreviados do contrato externo para os nomes internos. */
function parseCheckout(body) {
  const { usr, eml, pwd: password, c_id: courseId, card: cardNumber } = body || {};
  const name = toText(usr);
  const email = toText(eml);
  const validCourseId = courseId && ['number', 'string'].includes(typeof courseId);
  const validPassword = !password || typeof password === 'string';
  if (![name, email, cardNumber].every(isText) || !validCourseId || !validPassword) {
    throw new ValidationError('Bad Request');
  }
  return { name, email, password, courseId, cardNumber };
}

class CheckoutController {
  constructor(checkoutService) {
    this.checkoutService = checkoutService;
  }

  create = async (req, res) => {
    const enrollmentId = await this.checkoutService.checkout(parseCheckout(req.body));
    res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
  };
}

module.exports = CheckoutController;
