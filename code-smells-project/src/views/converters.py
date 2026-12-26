from werkzeug.routing import IntegerConverter

# Maior inteiro que o SQLite aceita como parâmetro.
MAX_INTEGER = 2**63 - 1


class IdConverter(IntegerConverter):
    """IDs acima do limite do banco equivalem ao maior ID possível, ou seja, "não encontrado"."""

    def to_python(self, value):
        return min(super().to_python(value), MAX_INTEGER)
