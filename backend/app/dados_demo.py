"""Dados fictícios de demonstração para o ambiente publicado (homologação com a comunidade).

Só são carregados quando CARREGAR_DADOS_DEMO=1 e o banco ainda não tem famílias.
Nenhum dado pessoal real: nomes, CPFs e endereços são inventados.
"""

import os
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import FUSO_HORARIO
from app.excecoes import Conflito
from app.models import Familia
from app.schemas import EntregaCriar, FamiliaCriar, MembroEntrada, UsuarioCriar
from app.servicos import entregas, familias
from app.servicos.autenticacao import criar_usuario
from app.utils import agora_local


def _membro(nome: str, nascimento: date, parentesco: str) -> MembroEntrada:
    return MembroEntrada(nome=nome, data_nascimento=nascimento, parentesco=parentesco)


def _voluntaria(sessao: Session, nome: str, email: str, senha: str):
    try:
        return criar_usuario(sessao, UsuarioCriar(nome=nome, email=email, senha=senha))
    except Conflito:
        from app.repositorios import usuario_por_email

        return usuario_por_email(sessao, email)


def carregar(sessao: Session) -> bool:
    """Cria voluntárias, famílias e entregas fictícias. Devolve False se já havia dados."""
    if sessao.scalar(select(Familia.id_familia).limit(1)) is not None:
        return False

    senha = os.getenv("DEMO_SENHA_VOLUNTARIAS")
    if not senha:
        raise RuntimeError("Defina DEMO_SENHA_VOLUNTARIAS para carregar os dados de demonstração.")
    rosangela = _voluntaria(sessao, "Rosângela", "rosangela@jardimesperanca.org.br", senha)
    claudia = _voluntaria(sessao, "Cláudia", "claudia@jardimesperanca.org.br", senha)

    maria = familias.cadastrar(sessao, FamiliaCriar(
        nome_responsavel="Maria da Silva Souza", cpf_responsavel="52998224725",
        telefone="11987654321", endereco="Rua das Acácias, 120 – Jardim Esperança",
        renda_familiar=Decimal("600"),
        membros=[
            _membro("Maria da Silva Souza", date(1984, 3, 12), "responsavel"),
            _membro("Ana Souza", date(2012, 5, 2), "filho"),
            _membro("Pedro Souza", date(2015, 9, 20), "filho"),
            _membro("Lucas Souza", date(2019, 1, 8), "filho"),
        ],
    ))
    aparecida = familias.cadastrar(sessao, FamiliaCriar(
        nome_responsavel="Maria Aparecida Lima", cpf_responsavel="11144477735",
        endereco="Travessa Esperança, 45 – Jardim Esperança", renda_familiar=Decimal("450"),
        membros=[
            _membro("Maria Aparecida Lima", date(1976, 7, 30), "responsavel"),
            _membro("João Lima", date(2009, 2, 14), "filho"),
        ],
    ))
    jose = familias.cadastrar(sessao, FamiliaCriar(
        nome_responsavel="José Carlos Pereira", cpf_responsavel="12345678909",
        endereco="Rua Sete, 310 – Jardim Esperança", renda_familiar=Decimal("700"),
        membros=[
            _membro("José Carlos Pereira", date(1969, 11, 3), "responsavel"),
            _membro("Marta Pereira", date(1972, 4, 21), "conjuge"),
            _membro("Rafael Pereira", date(2006, 6, 6), "filho"),
        ],
    ))

    # Entregas: Maria e José receberam no mês passado; Maria Aparecida já recebeu neste mês.
    hoje = agora_local()
    ano_ant, mes_ant = (hoje.year - 1, 12) if hoje.month == 1 else (hoje.year, hoje.month - 1)
    passado = datetime(ano_ant, mes_ant, 9, 10, 2, tzinfo=FUSO_HORARIO)
    neste_mes = min(datetime(hoje.year, hoje.month, 1, 9, 14, tzinfo=FUSO_HORARIO), hoje)
    entregas.registrar(sessao, EntregaCriar(id_familia=maria.id_familia, data_entrega=passado), rosangela)
    entregas.registrar(sessao, EntregaCriar(id_familia=jose.id_familia, data_entrega=passado), rosangela)
    entregas.registrar(sessao, EntregaCriar(id_familia=aparecida.id_familia, data_entrega=neste_mes), claudia)
    return True
