"""Funções auxiliares: documentos, datas e mascaramento de dados pessoais."""

import hashlib
import re
from datetime import date, datetime

from app.config import FUSO_HORARIO


def somente_digitos(valor: str | None) -> str:
    return re.sub(r"\D", "", valor or "")


def cpf_valido(cpf: str | None) -> bool:
    """Valida o CPF pelos dígitos verificadores."""
    cpf = somente_digitos(cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for posicao in (9, 10):
        soma = sum(int(cpf[i]) * ((posicao + 1) - i) for i in range(posicao))
        digito = (soma * 10) % 11 % 10
        if digito != int(cpf[posicao]):
            return False
    return True


def mascarar_cpf(cpf: str | None) -> str | None:
    """Exibe apenas os dígitos centrais: ***.456.789-**."""
    if not cpf:
        return None
    return f"***.{cpf[3:6]}.{cpf[6:9]}-**"


def mascarar_nis(nis: str | None) -> str | None:
    if not nis:
        return None
    return f"***{nis[3:8]}***"


def resumo_documento(documento: str | None) -> str | None:
    """Hash SHA-256 usado pela PWA para buscar por CPF/NIS sem guardar o documento no celular."""
    if not documento:
        return None
    return hashlib.sha256(documento.encode()).hexdigest()


def agora_local() -> datetime:
    return datetime.now(FUSO_HORARIO)


def para_horario_local(momento: datetime) -> datetime:
    """Datas sem fuso (SQLite) são tratadas como horário de Brasília."""
    if momento.tzinfo is None:
        return momento.replace(tzinfo=FUSO_HORARIO)
    return momento.astimezone(FUSO_HORARIO)


def mes_referencia(momento: datetime) -> date:
    local = para_horario_local(momento)
    return date(local.year, local.month, 1)


def formatar_data(momento: datetime) -> str:
    return para_horario_local(momento).strftime("%d/%m/%Y")


def formatar_hora(momento: datetime) -> str:
    return para_horario_local(momento).strftime("%Hh%M")
