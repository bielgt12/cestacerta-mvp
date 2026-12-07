"""Testes unitários da regra central: uma entrega por família por mês (RF05)."""

from datetime import datetime

import pytest

from app.config import FUSO_HORARIO
from app.excecoes import Conflito, NaoEncontrado, RegraViolada
from app.schemas import EntregaCriar
from app.servicos import entregas


def _entrega(id_familia: int, ano: int, mes: int, dia: int, origem: str = "online") -> EntregaCriar:
    return EntregaCriar(
        id_familia=id_familia,
        data_entrega=datetime(ano, mes, dia, 9, 0, tzinfo=FUSO_HORARIO),
        origem_registro=origem,
    )


def test_registra_primeira_entrega_do_mes(sessao, familia_maria, voluntaria):
    saida = entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 3, 5), voluntaria)
    assert saida.mes_referencia.isoformat() == "2026-03-01"
    assert saida.registrada_por == "Rosângela"
    assert saida.data_entrega == "05/03/2026"


def test_bloqueia_segunda_entrega_no_mesmo_mes(
    sessao, familia_maria, voluntaria, voluntaria_claudia
):
    entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 3, 5), voluntaria_claudia)

    with pytest.raises(Conflito) as erro:
        entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 3, 20), voluntaria)

    assert erro.value.detalhes["data_entrega_anterior"] == "05/03/2026"
    assert erro.value.detalhes["registrada_por"] == "Cláudia"
    assert len(entregas.historico(sessao, familia_maria.id_familia)) == 1


def test_permite_nova_entrega_no_mes_seguinte(sessao, familia_maria, voluntaria):
    entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 3, 5), voluntaria)
    entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 4, 2), voluntaria)
    assert len(entregas.historico(sessao, familia_maria.id_familia)) == 2


def test_recusa_entrega_para_familia_inativa(sessao, familia_inativa, voluntaria):
    with pytest.raises(RegraViolada):
        entregas.registrar(sessao, _entrega(familia_inativa.id_familia, 2026, 3, 5), voluntaria)


def test_recusa_entrega_para_familia_inexistente(sessao, voluntaria):
    with pytest.raises(NaoEncontrado):
        entregas.registrar(sessao, _entrega(999, 2026, 3, 5), voluntaria)


def test_entrega_offline_aplica_a_mesma_regra(sessao, familia_maria, voluntaria):
    entregas.registrar(sessao, _entrega(familia_maria.id_familia, 2026, 3, 5), voluntaria)
    with pytest.raises(Conflito):
        entregas.registrar(
            sessao, _entrega(familia_maria.id_familia, 2026, 3, 6, origem="offline"), voluntaria
        )
