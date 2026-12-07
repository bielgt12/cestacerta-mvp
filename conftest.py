"""Configuração compartilhada dos testes: banco SQLite em memória e usuários fictícios."""

import os

os.environ.setdefault("JWT_SECRET", "chave-exclusiva-para-testes-automatizados-0123456789")

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, obter_sessao
from app.main import app
from app.models import Familia, Membro, Usuario
from app.seguranca import gerar_hash_senha
from app.servicos.autenticacao import limitador

SENHA_TESTE = "SenhaDeTeste123"
_HASH_TESTE = gerar_hash_senha(SENHA_TESTE)

# CPFs fictícios com dígitos verificadores válidos (uso exclusivo em testes).
CPF_MARIA = "52998224725"
CPF_JOSE = "11144477735"


def gerar_cpf(base9: str) -> str:
    """Calcula os dígitos verificadores para montar um CPF fictício válido."""
    digitos = [int(d) for d in base9]
    for tamanho in (9, 10):
        soma = sum(d * ((tamanho + 1) - i) for i, d in enumerate(digitos[:tamanho]))
        digitos.append((soma * 10) % 11 % 10)
    return "".join(map(str, digitos))


@pytest.fixture
def sessao():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Sessao = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with Sessao() as s:
        yield s
    engine.dispose()


@pytest.fixture
def cliente(sessao):
    def _sessao_de_teste():
        yield sessao

    app.dependency_overrides[obter_sessao] = _sessao_de_teste
    limitador.limpar_tudo()
    yield TestClient(app)
    app.dependency_overrides.clear()
    limitador.limpar_tudo()


def _criar_usuario(sessao, nome: str, email: str, perfil: str, ativo: bool = True) -> Usuario:
    usuario = Usuario(
        nome=nome, email=email, senha_hash=_HASH_TESTE, perfil=perfil, ativo=ativo, token_versao=0
    )
    sessao.add(usuario)
    sessao.commit()
    return usuario


@pytest.fixture
def administradora(sessao) -> Usuario:
    return _criar_usuario(sessao, "Maria Aparecida", "admin@exemplo.org", "administradora")


@pytest.fixture
def voluntaria(sessao) -> Usuario:
    return _criar_usuario(sessao, "Rosângela", "rosangela@exemplo.org", "voluntaria")


@pytest.fixture
def voluntaria_claudia(sessao) -> Usuario:
    return _criar_usuario(sessao, "Cláudia", "claudia@exemplo.org", "voluntaria")


def fazer_login(cliente: TestClient, email: str, senha: str = SENHA_TESTE) -> dict:
    resposta = cliente.post("/auth/login", json={"email": email, "senha": senha})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


@pytest.fixture
def cabecalho_voluntaria(cliente, voluntaria) -> dict:
    return fazer_login(cliente, voluntaria.email)


@pytest.fixture
def cabecalho_admin(cliente, administradora) -> dict:
    return fazer_login(cliente, administradora.email)


def _criar_familia(sessao, nome: str, cpf: str | None, situacao: str = "ativa") -> Familia:
    familia = Familia(
        nome_responsavel=nome,
        cpf_responsavel=cpf,
        nis=None if cpf else "12345678901",
        endereco="Rua Fictícia, 100 - Jardim Esperança",
        renda_familiar=Decimal("1200.00"),
        situacao=situacao,
        membros=[
            Membro(nome=nome, data_nascimento=date(1985, 4, 10), parentesco="responsavel"),
        ],
    )
    sessao.add(familia)
    sessao.commit()
    return familia


@pytest.fixture
def familia_maria(sessao) -> Familia:
    return _criar_familia(sessao, "Maria da Silva Souza", CPF_MARIA)


@pytest.fixture
def familia_inativa(sessao) -> Familia:
    return _criar_familia(sessao, "José Carlos Pereira", CPF_JOSE, situacao="inativa")
