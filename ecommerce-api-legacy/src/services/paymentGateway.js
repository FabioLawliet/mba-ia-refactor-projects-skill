const { PAYMENT_STATUS } = require('../models/paymentModel');

const APPROVED_CARD_PREFIX = '4';

/** Gateway simulado: aprova cartões iniciados em 4. Nunca registre o número do cartão. */
class PaymentGateway {
  constructor(apiKey) {
    this.apiKey = apiKey; // será usada pela integração real
  }

  async charge({ cardNumber }) {
    return cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
  }
}

module.exports = PaymentGateway;
