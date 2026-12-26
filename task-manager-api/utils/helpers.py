from datetime import datetime, timezone


def utcnow():
    """Hora atual em UTC sem fuso, como as datas são gravadas no banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def percentage(part, total):
    return round((part / total) * 100, 2) if total else 0
