"""Validação dos dados de entrada e formato das respostas (camada de rotas)."""

import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator, model_validator

from app.utils import agora_local, cpf_valido, para_horario_local, somente_digitos

PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def texto_seguro(valor: str) -> str:
    """Rejeita < e >, que não têm uso legítimo em nomes e endereços (proteção contra XSS)."""
    valor = valor.strip()
    if "<" in valor or ">" in valor:
        raise ValueError("Os caracteres < e > não são permitidos.")
    return valor


TextoSeguro = Annotated[str, AfterValidator(texto_seguro)]


# ---------- Autenticação e usuários ----------


class LoginEntrada(BaseModel):
    email: str = Field(min_length=5, max_length=120)
    senha: str = Field(min_length=1, max_length=128)


class SessaoSaida(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nome: str
    perfil: str
    expira_em: datetime


class UsuarioCriar(BaseModel):
    nome: TextoSeguro = Field(min_length=2, max_length=100)
    email: str = Field(max_length=120)
    senha: str = Field(min_length=8, max_length=128)
    perfil: Literal["voluntaria", "administradora"] = "voluntaria"

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:
        valor = valor.strip().lower()
        if not PADRAO_EMAIL.match(valor):
            raise ValueError("E-mail inválido.")
        return valor

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, valor: str) -> str:
        if not (re.search(r"[A-Za-z]", valor) and re.search(r"\d", valor)):
            raise ValueError("A senha deve ter letras e números.")
        return valor


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_usuario: int
    nome: str
    email: str
    perfil: str
    ativo: bool


# ---------- Famílias ----------


class MembroEntrada(BaseModel):
    nome: TextoSeguro = Field(min_length=2, max_length=120)
    data_nascimento: date
    parentesco: Literal["responsavel", "conjuge", "filho", "outro"]

    @field_validator("data_nascimento")
    @classmethod
    def validar_nascimento(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("A data de nascimento não pode ser futura.")
        return valor


class MembroSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_membro: int
    nome: str
    data_nascimento: date
    parentesco: str


class FamiliaCriar(BaseModel):
    nome_responsavel: TextoSeguro = Field(min_length=3, max_length=120)
    cpf_responsavel: str | None = None
    nis: str | None = None
    telefone: str | None = Field(default=None, max_length=20)
    endereco: TextoSeguro = Field(min_length=3, max_length=200)
    renda_familiar: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    membros: list[MembroEntrada] = Field(default_factory=list, max_length=20)

    @field_validator("cpf_responsavel")
    @classmethod
    def validar_cpf(cls, valor: str | None) -> str | None:
        if valor is None or not valor.strip():
            return None
        digitos = somente_digitos(valor)
        if len(digitos) != 11:
            raise ValueError("CPF incompleto: digite os 11 números.")
        if not cpf_valido(digitos):
            raise ValueError("CPF inválido: confira os números digitados.")
        return digitos

    @field_validator("nis")
    @classmethod
    def validar_nis(cls, valor: str | None) -> str | None:
        if valor is None or not valor.strip():
            return None
        digitos = somente_digitos(valor)
        if len(digitos) != 11:
            raise ValueError("NIS incompleto: digite os 11 números.")
        return digitos

    @field_validator("telefone")
    @classmethod
    def validar_telefone(cls, valor: str | None) -> str | None:
        if valor is None or not valor.strip():
            return None
        digitos = somente_digitos(valor)
        if not 10 <= len(digitos) <= 11:
            raise ValueError("Telefone inválido: informe DDD e número.")
        return digitos

    @model_validator(mode="after")
    def exigir_documento(self) -> "FamiliaCriar":
        if not self.cpf_responsavel and not self.nis:
            raise ValueError("Informe o CPF ou o NIS do responsável.")
        return self


class FamiliaResumo(BaseModel):
    id_familia: int
    nome_responsavel: str
    cpf_mascarado: str | None
    nis_mascarado: str | None
    situacao: str
    total_membros: int
    endereco: str
    recebeu_no_mes: bool
    data_ultima_entrega: str | None
    # Ajuste da rodada 1 de validação: o aviso "Já recebeu" mostra quem entregou e a que horas.
    hora_ultima_entrega: str | None = None
    registrada_por: str | None = None


class FamiliaFicha(FamiliaResumo):
    membros: list[MembroSaida]


class FamiliaSincronizacao(BaseModel):
    """Dados mínimos guardados no celular para busca offline (sem CPF/NIS em texto)."""

    id_familia: int
    nome_responsavel: str
    cpf_mascarado: str | None
    cpf_resumo: str | None
    nis_resumo: str | None
    situacao: str
    total_membros: int
    endereco: str
    recebeu_no_mes: bool
    data_ultima_entrega: str | None
    hora_ultima_entrega: str | None = None
    registrada_por: str | None = None


# ---------- Entregas ----------


class EntregaCriar(BaseModel):
    id_familia: int = Field(gt=0)
    # Preenchida pela PWA quando a entrega foi feita sem internet e é sincronizada depois.
    data_entrega: datetime | None = None
    inicio_atendimento: datetime | None = None
    origem_registro: Literal["online", "offline"] = "online"

    @field_validator("data_entrega", "inicio_atendimento")
    @classmethod
    def validar_data(cls, valor: datetime | None) -> datetime | None:
        if valor is None:
            return None
        if para_horario_local(valor) > agora_local() + timedelta(minutes=5):
            raise ValueError("A data não pode estar no futuro.")
        return valor


class EntregaSaida(BaseModel):
    id_entrega: int
    id_familia: int
    nome_responsavel: str
    data_entrega: str
    hora_entrega: str
    mes_referencia: date
    origem_registro: str
    registrada_por: str
