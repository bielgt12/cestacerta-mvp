"""Testes de integração do cadastro e da busca de famílias (RF02 / RF03 / RNF02)."""

from sqlalchemy import func, select

from app.models import Familia
from tests.conftest import CPF_MARIA, gerar_cpf

NOVA_FAMILIA = {
    "nome_responsavel": "Ana Beatriz Ramos",
    "cpf_responsavel": gerar_cpf("123456789"),
    "telefone": "(11) 98888-7777",
    "endereco": "Rua das Flores, 25 - Jardim Esperança",
    "renda_familiar": "950.00",
    "membros": [
        {"nome": "Ana Beatriz Ramos", "data_nascimento": "1990-06-15", "parentesco": "responsavel"},
        {"nome": "Lucas Ramos", "data_nascimento": "2015-02-01", "parentesco": "filho"},
    ],
}


def test_cadastra_familia_e_devolve_cpf_mascarado(cliente, cabecalho_voluntaria):
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=NOVA_FAMILIA)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["cpf_mascarado"].startswith("***.")
    assert NOVA_FAMILIA["cpf_responsavel"] not in resposta.text
    assert corpo["total_membros"] == 2
    assert corpo["recebeu_no_mes"] is False


def test_aceita_cpf_com_pontuacao(cliente, cabecalho_voluntaria):
    dados = {**NOVA_FAMILIA, "cpf_responsavel": "529.982.247-25"}
    assert cliente.post("/familias", headers=cabecalho_voluntaria, json=dados).status_code == 201


def test_recusa_cpf_invalido_com_mensagem_clara(cliente, cabecalho_voluntaria):
    dados = {**NOVA_FAMILIA, "cpf_responsavel": "12345678900"}
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=dados)
    assert resposta.status_code == 422
    assert "CPF inválido" in resposta.text


def test_recusa_familia_sem_cpf_e_sem_nis(cliente, cabecalho_voluntaria):
    dados = {**NOVA_FAMILIA, "cpf_responsavel": None}
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=dados)
    assert resposta.status_code == 422
    assert "Informe o CPF ou o NIS" in resposta.text


def test_recusa_cpf_ja_cadastrado(cliente, cabecalho_voluntaria, familia_maria):
    dados = {**NOVA_FAMILIA, "cpf_responsavel": CPF_MARIA}
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=dados)
    assert resposta.status_code == 409


def test_recusa_script_no_nome_xss(cliente, cabecalho_voluntaria):
    dados = {**NOVA_FAMILIA, "nome_responsavel": "<script>alert(1)</script>"}
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=dados)
    assert resposta.status_code == 422

    dados = {**NOVA_FAMILIA, "endereco": '<img src=x onerror="alert(1)">'}
    resposta = cliente.post("/familias", headers=cabecalho_voluntaria, json=dados)
    assert resposta.status_code == 422


def test_busca_por_nome(cliente, cabecalho_voluntaria, familia_maria):
    resposta = cliente.get("/familias", headers=cabecalho_voluntaria, params={"q": "maria"})
    assert resposta.status_code == 200
    resultados = resposta.json()
    assert [r["nome_responsavel"] for r in resultados] == ["Maria da Silva Souza"]
    assert resultados[0]["cpf_mascarado"] == "***.982.247-**"
    # Ajuste da rodada 1: o endereço aparece na busca para diferenciar nomes parecidos.
    assert resultados[0]["endereco"] == "Rua Fictícia, 100 - Jardim Esperança"


def test_busca_por_cpf_completo(cliente, cabecalho_voluntaria, familia_maria):
    resposta = cliente.get(
        "/familias", headers=cabecalho_voluntaria, params={"q": "529.982.247-25"}
    )
    assert resposta.status_code == 200
    assert len(resposta.json()) == 1


def test_busca_exige_tres_letras(cliente, cabecalho_voluntaria):
    resposta = cliente.get("/familias", headers=cabecalho_voluntaria, params={"q": "ma"})
    assert resposta.status_code == 422
    assert "pelo menos 3 letras" in resposta.json()["mensagem"]


def test_busca_com_injecao_de_sql_nao_afeta_o_banco(
    cliente, sessao, cabecalho_voluntaria, familia_maria
):
    resposta = cliente.get(
        "/familias", headers=cabecalho_voluntaria, params={"q": "'; DROP TABLE familia; --"}
    )
    assert resposta.status_code == 200
    assert resposta.json() == []
    assert sessao.scalar(select(func.count()).select_from(Familia)) == 1


def test_sincronizacao_nao_envia_cpf_em_texto(cliente, cabecalho_voluntaria, familia_maria):
    resposta = cliente.get("/familias/sincronizacao", headers=cabecalho_voluntaria)
    assert resposta.status_code == 200
    assert CPF_MARIA not in resposta.text
    assert len(resposta.json()[0]["cpf_resumo"]) == 64
