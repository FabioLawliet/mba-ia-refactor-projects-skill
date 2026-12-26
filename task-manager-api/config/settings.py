import logging
import os
import secrets

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


def _secret_key():
    key = os.environ.get('SECRET_KEY')
    if not key:
        logger.warning('SECRET_KEY não definida: usando uma chave temporária, válida até o próximo boot')
        key = secrets.token_hex(32)
    return key


def load_settings():
    load_dotenv()
    return {
        'SECRET_KEY': _secret_key(),
        'SQLALCHEMY_DATABASE_URI': os.environ.get('DATABASE_URL', 'sqlite:///tasks.db'),
        'HOST': os.environ.get('HOST', '127.0.0.1'),
        'PORT': int(os.environ.get('PORT', '5000')),
        'DEBUG': os.environ.get('DEBUG', 'false').strip().lower() in ('1', 'true', 'yes'),
        'CORS_ORIGINS': [origin.strip() for origin in os.environ.get('CORS_ORIGINS', '*').split(',')],
        'SMTP_HOST': os.environ.get('SMTP_HOST', 'smtp.gmail.com'),
        'SMTP_PORT': int(os.environ.get('SMTP_PORT', '587')),
        'SMTP_USER': os.environ.get('SMTP_USER'),
        'SMTP_PASSWORD': os.environ.get('SMTP_PASSWORD'),
    }
