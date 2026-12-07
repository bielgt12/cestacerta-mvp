"""Entidades do MVP: usuario, familia, membro e entrega."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Usuario(Base):
    __tablename__ = "usuario"
    __table_args__ = (
        CheckConstraint("perfil IN ('voluntaria', 'administradora')", name="ck_usuario_perfil"),
    )

    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    # Somente o hash bcrypt da senha é armazenado, nunca a senha em texto limpo.
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[str] = mapped_column(String(20), default="voluntaria")
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    # Incrementado no logout ou na desativação: invalida tokens emitidos antes.
    token_versao: Mapped[int] = mapped_column(Integer, default=0)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Familia(Base):
    __tablename__ = "familia"
    __table_args__ = (
        CheckConstraint(
            "cpf_responsavel IS NOT NULL OR nis IS NOT NULL", name="ck_familia_documento"
        ),
        CheckConstraint("situacao IN ('ativa', 'inativa')", name="ck_familia_situacao"),
        CheckConstraint("renda_familiar >= 0", name="ck_familia_renda"),
    )

    id_familia: Mapped[int] = mapped_column(primary_key=True)
    nome_responsavel: Mapped[str] = mapped_column(String(120), index=True)
    cpf_responsavel: Mapped[str | None] = mapped_column(String(11), unique=True, nullable=True)
    nis: Mapped[str | None] = mapped_column(String(11), unique=True, nullable=True)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    endereco: Mapped[str] = mapped_column(String(200))
    renda_familiar: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    situacao: Mapped[str] = mapped_column(String(10), default="ativa")
    data_cadastro: Mapped[date] = mapped_column(Date, default=date.today)

    membros: Mapped[list["Membro"]] = relationship(
        back_populates="familia", cascade="all, delete-orphan", lazy="selectin"
    )


class Membro(Base):
    __tablename__ = "membro"
    __table_args__ = (
        CheckConstraint(
            "parentesco IN ('responsavel', 'conjuge', 'filho', 'outro')",
            name="ck_membro_parentesco",
        ),
    )

    id_membro: Mapped[int] = mapped_column(primary_key=True)
    id_familia: Mapped[int] = mapped_column(ForeignKey("familia.id_familia"), index=True)
    nome: Mapped[str] = mapped_column(String(120))
    data_nascimento: Mapped[date] = mapped_column(Date)
    parentesco: Mapped[str] = mapped_column(String(20))

    familia: Mapped[Familia] = relationship(back_populates="membros")


class Entrega(Base):
    __tablename__ = "entrega"
    __table_args__ = (
        # Segunda barreira contra duplicidade: uma entrega por família por mês.
        UniqueConstraint("id_familia", "mes_referencia", name="uq_entrega_familia_mes"),
        CheckConstraint("origem_registro IN ('online', 'offline')", name="ck_entrega_origem"),
    )

    id_entrega: Mapped[int] = mapped_column(primary_key=True)
    id_familia: Mapped[int] = mapped_column(ForeignKey("familia.id_familia"), index=True)
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuario.id_usuario"))
    data_entrega: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    mes_referencia: Mapped[date] = mapped_column(Date)
    inicio_atendimento: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    origem_registro: Mapped[str] = mapped_column(String(10), default="online")

    usuario: Mapped[Usuario] = relationship(lazy="joined")
