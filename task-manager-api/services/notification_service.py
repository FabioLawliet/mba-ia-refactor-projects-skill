"""Envio de e-mails. Ainda não é acionado por nenhuma rota, como na versão original."""
import logging
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, config):
        self.host = config['SMTP_HOST']
        self.port = config['SMTP_PORT']
        self.user = config['SMTP_USER']
        self.password = config['SMTP_PASSWORD']

    def send_email(self, to, subject, body):
        try:
            message = EmailMessage()
            message['From'], message['To'], message['Subject'] = self.user, to, subject
            message.set_content(body)
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(message)
        except (smtplib.SMTPException, OSError, ValueError):  # ValueError: quebra de linha no assunto
            logger.exception('Falha ao enviar e-mail')
            return False
        return True

    def notify_task_assigned(self, user, task):
        return self.send_email(
            user.email,
            f'Nova task atribuída: {task.title}',
            f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
            f'Prioridade: {task.priority}\nStatus: {task.status}',
        )

    def notify_task_overdue(self, user, task):
        return self.send_email(
            user.email,
            f'Task atrasada: {task.title}',
            f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}",
        )
