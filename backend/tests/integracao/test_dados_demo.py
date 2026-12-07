"""Dados fictícios do ambiente publicado: carregam uma vez e respeitam as regras do sistema."""

from app import dados_demo
from app.models import Entrega, Familia


def test_carrega_dados_ficticios_uma_unica_vez(sessao, monkeypatch):
    monkeypatch.setenv("DEMO_SENHA_VOLUNTARIAS", "SenhaDemo123")

    assert dados_demo.carregar(sessao) is True
    assert sessao.query(Familia).count() == 3
    assert sessao.query(Entrega).count() == 3

    assert dados_demo.carregar(sessao) is False
    assert sessao.query(Familia).count() == 3
