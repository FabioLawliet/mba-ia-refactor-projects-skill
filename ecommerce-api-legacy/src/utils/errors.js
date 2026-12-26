class AppError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

class ValidationError extends AppError {
  constructor(message) { super(message, 400); }
}

class PaymentDeniedError extends AppError {
  constructor(message) { super(message, 400); }
}

class NotFoundError extends AppError {
  constructor(message) { super(message, 404); }
}

module.exports = { AppError, ValidationError, PaymentDeniedError, NotFoundError };
