"""Notificações simuladas: apenas registram em log o que seria enviado."""
import logging

from src.models.pedido_model import STATUS_APROVADO, STATUS_CANCELADO

logger = logging.getLogger(__name__)


def pedido_criado(pedido_id, usuario_id):
    for canal in ("e-mail", "SMS", "push"):
        logger.info("Notificação por %s: pedido %s criado para o usuário %s", canal, pedido_id, usuario_id)


def status_alterado(pedido_id, status):
    if status == STATUS_APROVADO:
        logger.info("Pedido %s aprovado: preparar envio", pedido_id)
    elif status == STATUS_CANCELADO:
        logger.info("Pedido %s cancelado: devolver estoque", pedido_id)
