"""Camada de acesso a dados. Única camada que consulta o banco.

Todas as consultas usam o SQLAlchemy, que envia os valores como parâmetros,
separados do comando SQL (proteção contra injeção de SQL).
"""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Entrega, Familia, Usuario

LIMITE_BUSCA = 20


# ---------- Usuários ----------


def usuario_por_email(sessao: Session, email: str) -> Usuario | None:
    return sessao.scalar(select(Usuario).where(Usuario.email == email))


def usuario_por_id(sessao: Session, id_usuario: int) -> Usuario | None:
    return sessao.get(Usuario, id_usuario)


def listar_usuarios(sessao: Session) -> list[Usuario]:
    return list(sessao.scalars(select(Usuario).order_by(Usuario.nome)))


# ---------- Famílias ----------


def familia_por_id(sessao: Session, id_familia: int) -> Familia | None:
    return sessao.get(Familia, id_familia)


def familia_por_cpf(sessao: Session, cpf: str) -> Familia | None:
    return sessao.scalar(select(Familia).where(Familia.cpf_responsavel == cpf))


def familia_por_nis(sessao: Session, nis: str) -> Familia | None:
    return sessao.scalar(select(Familia).where(Familia.nis == nis))


def familias_por_documento(sessao: Session, documento: str) -> list[Familia]:
    consulta = select(Familia).where(
        (Familia.cpf_responsavel == documento) | (Familia.nis == documento)
    )
    return list(sessao.scalars(consulta))


def familias_por_nome(sessao: Session, termo: str) -> list[Familia]:
    termo_escapado = termo.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    consulta = (
        select(Familia)
        .where(func.lower(Familia.nome_responsavel).like(f"%{termo_escapado.lower()}%", escape="\\"))
        .order_by(Familia.nome_responsavel)
        .limit(LIMITE_BUSCA)
    )
    return list(sessao.scalars(consulta))


def familias_ativas(sessao: Session) -> list[Familia]:
    consulta = (
        select(Familia).where(Familia.situacao == "ativa").order_by(Familia.nome_responsavel)
    )
    return list(sessao.scalars(consulta))


# ---------- Entregas ----------


def entrega_do_mes(sessao: Session, id_familia: int, mes: date) -> Entrega | None:
    consulta = select(Entrega).where(
        Entrega.id_familia == id_familia, Entrega.mes_referencia == mes
    )
    return sessao.scalar(consulta)


def entregas_da_familia(sessao: Session, id_familia: int) -> list[Entrega]:
    consulta = (
        select(Entrega)
        .where(Entrega.id_familia == id_familia)
        .order_by(Entrega.data_entrega.desc())
    )
    return list(sessao.scalars(consulta))


def ultimas_entregas(sessao: Session, ids_familias: list[int]) -> dict[int, Entrega]:
    """Última entrega de cada família informada."""
    if not ids_familias:
        return {}
    consulta = (
        select(Entrega)
        .where(Entrega.id_familia.in_(ids_familias))
        .order_by(Entrega.id_familia, Entrega.data_entrega.desc())
    )
    resultado: dict[int, Entrega] = {}
    for entrega in sessao.scalars(consulta):
        resultado.setdefault(entrega.id_familia, entrega)
    return resultado
