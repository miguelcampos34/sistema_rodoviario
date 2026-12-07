"""Definição de campos de formulário e conversão de entrada do usuário (sem Tkinter)."""
from dataclasses import dataclass
from typing import Any, Callable, List, Optional, Tuple

from .conversao import br_para_iso, parse_decimal

TIPOS_TEXTO = ("texto", "longo", "cpf", "telefone")


@dataclass
class Campo:
    chave: str
    rotulo: str
    tipo: str = "texto"  # texto, longo, cpf, telefone, inteiro, decimal, bool, escolha, relacao, datahora
    obrigatorio: bool = False
    opcoes: Optional[List[Tuple[Any, str]]] = None  # para 'escolha'
    recurso: Optional[str] = None  # para 'relacao'
    rotulo_opcao: Optional[Callable[[dict], str]] = None
    filtro_opcoes: Optional[dict] = None
    padrao: Any = None
    ajuda: str = ""
    minimo: Optional[float] = None


def converter_campo(campo, bruto):
    """Converte o valor digitado para o tipo esperado pela API; levanta ValueError com mensagem amigável."""
    if campo.tipo == "bool":
        return bool(bruto)
    if campo.tipo in ("escolha", "relacao"):
        if bruto in (None, ""):
            if campo.obrigatorio:
                raise ValueError(f"Selecione {campo.rotulo}.")
            return None
        return bruto
    texto = "" if bruto is None else str(bruto).strip()
    if texto == "":
        if campo.obrigatorio:
            raise ValueError(f"Informe {campo.rotulo}.")
        return "" if campo.tipo in TIPOS_TEXTO else None
    if campo.tipo == "inteiro":
        try:
            numero = int(texto)
        except ValueError:
            raise ValueError(f"{campo.rotulo}: informe um número inteiro.")
        _checar_minimo(campo, numero)
        return numero
    if campo.tipo == "decimal":
        try:
            numero = parse_decimal(texto)
        except ValueError:
            raise ValueError(f"{campo.rotulo}: informe um valor numérico (ex.: 1250,50).")
        _checar_minimo(campo, numero)
        return str(numero)
    if campo.tipo == "datahora":
        try:
            return br_para_iso(texto)
        except ValueError:
            raise ValueError(f"{campo.rotulo}: use o formato dd/mm/aaaa HH:MM.")
    return texto


def _checar_minimo(campo, numero):
    if campo.minimo is not None and numero < campo.minimo:
        raise ValueError(f"{campo.rotulo} não pode ser menor que {campo.minimo:g}.")
