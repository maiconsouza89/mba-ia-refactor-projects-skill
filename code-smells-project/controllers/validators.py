"""Validação de entrada na borda dos controllers. Falha → ValidationError (400 pelo error handler)."""
import re

from models import ValidationError
from models.pedido_model import STATUS_VALIDOS
from models.produto_model import CATEGORIA_PADRAO, CATEGORIAS_VALIDAS, NOME_MAX, NOME_MIN
from models.usuario_model import SENHA_MIN

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_int(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)


def _is_number(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _texto_obrigatorio(corpo, campo):
    valor = corpo.get(campo, "")
    if not isinstance(valor, str):
        raise ValidationError(campo.capitalize() + " deve ser texto")
    return valor.strip()


def exigir_objeto(corpo):
    if not isinstance(corpo, dict) or not corpo:
        raise ValidationError("Dados inválidos")
    return corpo


def validar_produto(corpo):
    """Corpo de criação/atualização de produto. Devolve os campos normalizados."""
    corpo = exigir_objeto(corpo)
    if "nome" not in corpo:
        raise ValidationError("Nome é obrigatório")
    if "preco" not in corpo:
        raise ValidationError("Preço é obrigatório")
    if "estoque" not in corpo:
        raise ValidationError("Estoque é obrigatório")

    campos = {
        "nome": corpo["nome"],
        "descricao": corpo.get("descricao", ""),
        "preco": corpo["preco"],
        "estoque": corpo["estoque"],
        "categoria": corpo.get("categoria", CATEGORIA_PADRAO),
    }

    if not isinstance(campos["nome"], str):
        raise ValidationError("Nome deve ser texto")
    if campos["descricao"] is None:
        campos["descricao"] = ""
    if not isinstance(campos["descricao"], str):
        raise ValidationError("Descrição deve ser texto")
    if not _is_number(campos["preco"]):
        raise ValidationError("Preço deve ser numérico")
    if not _is_int(campos["estoque"]):
        raise ValidationError("Estoque deve ser inteiro")
    if campos["preco"] < 0:
        raise ValidationError("Preço não pode ser negativo")
    if campos["estoque"] < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(campos["nome"]) < NOME_MIN:
        raise ValidationError("Nome muito curto")
    if len(campos["nome"]) > NOME_MAX:
        raise ValidationError("Nome muito longo")
    if campos["categoria"] not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS))
    return campos


def validar_filtros_busca(args):
    """Query string de /produtos/busca."""
    filtros = {
        "termo": args.get("q", ""),
        "categoria": args.get("categoria", None),
        "preco_min": None,
        "preco_max": None,
    }
    for campo in ("preco_min", "preco_max"):
        valor = args.get(campo, None)
        if valor:
            try:
                filtros[campo] = float(valor)
            except ValueError:
                raise ValidationError(campo + " deve ser numérico") from None
    return filtros


def validar_usuario(corpo):
    corpo = exigir_objeto(corpo)
    nome = _texto_obrigatorio(corpo, "nome")
    email = _texto_obrigatorio(corpo, "email")
    senha = corpo.get("senha", "")
    if not isinstance(senha, str):
        raise ValidationError("Senha deve ser texto")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    if not _EMAIL.match(email):
        raise ValidationError("Email inválido")
    if len(senha) < SENHA_MIN:
        raise ValidationError("Senha deve ter pelo menos " + str(SENHA_MIN) + " caracteres")
    return {"nome": nome, "email": email, "senha": senha}


def validar_login(corpo):
    if not isinstance(corpo, dict):
        raise ValidationError("Email e senha são obrigatórios")
    email = corpo.get("email", "")
    senha = corpo.get("senha", "")
    if not isinstance(email, str) or not isinstance(senha, str) or not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def validar_pedido(corpo):
    corpo = exigir_objeto(corpo)
    usuario_id = corpo.get("usuario_id")
    itens = corpo.get("itens", [])

    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not _is_int(usuario_id) or usuario_id <= 0:
        raise ValidationError("Usuario ID deve ser inteiro positivo")
    if not isinstance(itens, list) or len(itens) == 0:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    validados = []
    for posicao, item in enumerate(itens, start=1):
        if not isinstance(item, dict):
            raise ValidationError("Item " + str(posicao) + " inválido")
        produto_id = item.get("produto_id")
        quantidade = item.get("quantidade")
        if not _is_int(produto_id) or produto_id <= 0:
            raise ValidationError("Item " + str(posicao) + ": produto_id deve ser inteiro positivo")
        if not _is_int(quantidade) or quantidade < 1:
            raise ValidationError("Item " + str(posicao) + ": quantidade deve ser inteiro maior ou igual a 1")
        validados.append({"produto_id": produto_id, "quantidade": quantidade})
    return usuario_id, validados


def validar_status(corpo):
    if not isinstance(corpo, dict):
        raise ValidationError("Status inválido")
    novo_status = corpo.get("status", "")
    if novo_status not in STATUS_VALIDOS:
        raise ValidationError("Status inválido")
    return novo_status


def validar_consulta(corpo):
    if not isinstance(corpo, dict):
        raise ValidationError("Query não informada")
    consulta = corpo.get("sql", "")
    if not consulta:
        raise ValidationError("Query não informada")
    if not isinstance(consulta, str):
        raise ValidationError("Query não permitida")
    return consulta
