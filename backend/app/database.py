"""Conexão com o banco de dados (PostgreSQL em produção, SQLite em desenvolvimento e testes)."""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import configuracoes


class Base(DeclarativeBase):
    pass


def criar_engine(url: str):
    argumentos = {}
    if url.startswith("sqlite"):
        argumentos["connect_args"] = {"check_same_thread": False}
    return create_engine(url, pool_pre_ping=True, **argumentos)


engine = criar_engine(configuracoes.database_url)
SessaoLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def obter_sessao() -> Iterator[Session]:
    sessao = SessaoLocal()
    try:
        yield sessao
    finally:
        sessao.close()
