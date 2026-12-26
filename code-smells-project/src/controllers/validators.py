"""Validação de entrada. As mensagens fazem parte do contrato da API."""
import math

from src.errors import ValidationError
from src.models.pedido_model import STATUS_VALIDOS
from src.models.produto_model import CATEGORIA_PADRAO, CATEGORIAS_VALIDAS

NOME_MIN, NOME_MAX = 2, 200
MAX_INTEIRO = 2**63 - 1  # limite do SQLite


def _eh_inteiro(valor):
    return isinstance(valor, int) and not isinstance(valor, bool) and abs(valor) <= MAX_INTEIRO


def _converter_preco(valor):
    """Converte para float; devolve None se não for um número finito."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    try:
        preco = float(valor)
    except OverflowError:
        return None
    return preco if math.isfinite(preco) else None


def _converter_id(valor):
    """Aceita IDs inteiros também em texto ("2"), como a API sempre aceitou; None se inválido."""
    if isinstance(valor, str) and valor.isascii() and valor.isdigit():
        valor = int(valor)
    return valor if _eh_inteiro(valor) else None


def _exigir_objeto(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")


def _exigir_textos(dados, campos):
    for campo in campos:
        if not isinstance(dados.get(campo, ""), str):
            raise ValidationError(f"Campo {campo} deve ser texto")


def validar_produto(dados):
    _exigir_objeto(dados)
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if campo not in dados:
            raise ValidationError(f"{rotulo} é obrigatório")
    _exigir_textos(dados, ("nome", "descricao", "categoria"))
    preco = _converter_preco(dados["preco"])
    if preco is None:
        raise ValidationError("Preço inválido")
    if not _eh_inteiro(dados["estoque"]):
        raise ValidationError("Estoque inválido")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if dados["estoque"] < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(dados["nome"]) < NOME_MIN:
        raise ValidationError("Nome muito curto")
    if len(dados["nome"]) > NOME_MAX:
        raise ValidationError("Nome muito longo")
    categoria = dados.get("categoria", CATEGORIA_PADRAO)
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError(f"Categoria inválida. Válidas: {CATEGORIAS_VALIDAS}")
    return {
        "nome": dados["nome"],
        "descricao": dados.get("descricao", ""),
        "preco": preco,
        "estoque": dados["estoque"],
        "categoria": categoria,
    }


def validar_preco_da_busca(valor, campo):
    if not valor:
        return None
    try:
        preco = float(valor)
    except ValueError:
        preco = math.nan
    if not math.isfinite(preco):
        raise ValidationError(f"{campo} inválido")
    return preco


def validar_usuario(dados):
    _exigir_objeto(dados)
    _exigir_textos(dados, ("nome", "email", "senha"))
    nome, email, senha = (dados.get(campo, "") for campo in ("nome", "email", "senha"))
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    return nome, email, senha


def validar_login(dados):
    _exigir_objeto(dados)
    _exigir_textos(dados, ("email", "senha"))
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def validar_pedido(dados):
    _exigir_objeto(dados)
    usuario_id, itens = dados.get("usuario_id"), dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    usuario_id = _converter_id(usuario_id)
    if usuario_id is None:
        raise ValidationError("Usuario ID inválido")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list) or not all(isinstance(item, dict) for item in itens):
        raise ValidationError("Itens inválidos")
    itens_validos = []
    for item in itens:
        produto_id = _converter_id(item.get("produto_id"))
        if produto_id is None:
            raise ValidationError("Item sem produto_id válido")
        if not _eh_inteiro(item.get("quantidade")) or item["quantidade"] <= 0:
            raise ValidationError("Quantidade deve ser um inteiro maior que zero")
        itens_validos.append({"produto_id": produto_id, "quantidade": item["quantidade"]})
    return usuario_id, itens_validos


def validar_status(dados):
    _exigir_objeto(dados)
    if dados.get("status") not in STATUS_VALIDOS:
        raise ValidationError("Status inválido")
    return dados["status"]


def validar_consulta(dados):
    sql = dados.get("sql") if isinstance(dados, dict) else None
    if not sql or not isinstance(sql, str):
        raise ValidationError("Query não informada")
    if not sql.strip().upper().startswith("SELECT"):
        raise ValidationError("Somente consultas SELECT são permitidas")
    return sql
