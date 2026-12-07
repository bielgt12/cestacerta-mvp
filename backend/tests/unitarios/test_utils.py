"""Testes unitários das funções de documentos, datas e mascaramento."""

from datetime import datetime

from app.config import FUSO_HORARIO
from app.utils import cpf_valido, mascarar_cpf, mes_referencia, somente_digitos
from tests.conftest import CPF_JOSE, CPF_MARIA, gerar_cpf


def test_cpf_valido_aceita_cpf_com_digitos_corretos():
    assert cpf_valido(CPF_MARIA)
    assert cpf_valido("111.444.777-35")


def test_cpf_valido_recusa_digito_verificador_errado():
    assert not cpf_valido("52998224724")


def test_cpf_valido_recusa_numeros_repetidos_e_tamanho_errado():
    assert not cpf_valido("11111111111")
    assert not cpf_valido("1234567890")
    assert not cpf_valido("")


def test_gerador_de_cpf_dos_testes_produz_cpf_valido():
    assert gerar_cpf("529982247") == CPF_MARIA
    assert gerar_cpf("111444777") == CPF_JOSE


def test_mascarar_cpf_exibe_apenas_digitos_centrais():
    assert mascarar_cpf(CPF_MARIA) == "***.982.247-**"
    assert mascarar_cpf(None) is None


def test_somente_digitos_remove_pontuacao():
    assert somente_digitos("529.982.247-25") == CPF_MARIA


def test_mes_referencia_e_o_primeiro_dia_do_mes_no_horario_de_brasilia():
    momento = datetime(2027, 3, 31, 23, 30, tzinfo=FUSO_HORARIO)
    assert mes_referencia(momento).isoformat() == "2027-03-01"


def test_url_do_banco_da_nuvem_usa_driver_psycopg():
    from app.config import normalizar_url_banco

    assert normalizar_url_banco("postgres://u:s@host/db") == "postgresql+psycopg://u:s@host/db"
    assert normalizar_url_banco("postgresql://u:s@host/db") == "postgresql+psycopg://u:s@host/db"
    assert normalizar_url_banco("sqlite:///./x.db") == "sqlite:///./x.db"
