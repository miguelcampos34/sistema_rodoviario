"""Formatação e conversão de valores (sem dependência de Tkinter; testável)."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation


def parse_decimal(texto):
    """Aceita '1234.56' ou '1.234,56'. Se houver vírgula, ela é o separador decimal."""
    t = str(texto).strip().replace("R$", "").replace(" ", "")
    if not t:
        raise ValueError("vazio")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"Valor numérico inválido: {texto}")


def formatar_moeda(valor):
    if valor in (None, ""):
        return "—"
    try:
        d = Decimal(str(valor))
    except InvalidOperation:
        return str(valor)
    texto = f"{d:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def somente_digitos(valor):
    return re.sub(r"\D", "", "" if valor is None else str(valor))


def formatar_cpf(valor):
    d = somente_digitos(valor)
    if len(d) != 11:
        return str(valor or "")
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def formatar_telefone(valor):
    d = somente_digitos(valor)
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    return str(valor or "")


def formatar_duracao(minutos):
    if minutos in (None, ""):
        return "—"
    minutos = int(minutos)
    return f"{minutos // 60}h{minutos % 60:02d}"


def formatar_sim_nao(valor):
    return "Sim" if valor else "Não"


def _parse_iso(texto):
    return datetime.fromisoformat(str(texto).replace("Z", "+00:00"))


def iso_para_br(valor, com_hora=True):
    if not valor:
        return "—"
    try:
        dt = _parse_iso(valor)
    except ValueError:
        return str(valor)
    return dt.strftime("%d/%m/%Y %H:%M" if com_hora else "%d/%m/%Y")


def br_para_iso(texto):
    """'dd/mm/aaaa HH:MM' (ou só a data) -> ISO 8601."""
    t = str(texto).strip()
    for formato in ("%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return datetime.strptime(t, formato).isoformat(timespec="seconds")
        except ValueError:
            continue
    raise ValueError("Data/hora inválida. Use o formato dd/mm/aaaa HH:MM.")


def normalizar_busca(termo):
    """CPF digitado com máscara vira só dígitos (o backend armazena sem máscara)."""
    t = (termo or "").strip()
    if re.fullmatch(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", t):
        return somente_digitos(t)
    return t
