"""Testes de integração do fluxo central: buscar, registrar e bloquear duplicidade (RF04 / RF05 / RF06)."""


def test_registra_entrega_e_atualiza_status_da_familia(
    cliente, cabecalho_voluntaria, familia_maria
):
    resposta = cliente.post(
        "/entregas", headers=cabecalho_voluntaria, json={"id_familia": familia_maria.id_familia}
    )
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["registrada_por"] == "Rosângela"
    assert corpo["origem_registro"] == "online"

    ficha = cliente.get(f"/familias/{familia_maria.id_familia}", headers=cabecalho_voluntaria)
    assert ficha.json()["recebeu_no_mes"] is True


def test_ficha_mostra_quem_registrou_e_horario_da_ultima_entrega(
    cliente, cabecalho_voluntaria, familia_maria
):
    """Ajuste da rodada 1: o aviso "Já recebeu" informa quem entregou e a que horas."""
    entrega = cliente.post(
        "/entregas", headers=cabecalho_voluntaria, json={"id_familia": familia_maria.id_familia}
    ).json()

    ficha = cliente.get(f"/familias/{familia_maria.id_familia}", headers=cabecalho_voluntaria)
    corpo = ficha.json()
    assert corpo["registrada_por"] == "Rosângela"
    assert corpo["hora_ultima_entrega"] == entrega["hora_entrega"]


def test_segunda_entrega_no_mes_retorna_409_com_data_anterior(
    cliente, cabecalho_voluntaria, familia_maria
):
    corpo = {"id_familia": familia_maria.id_familia}
    primeira = cliente.post("/entregas", headers=cabecalho_voluntaria, json=corpo)
    segunda = cliente.post("/entregas", headers=cabecalho_voluntaria, json=corpo)

    assert segunda.status_code == 409
    erro = segunda.json()
    assert "já recebeu a cesta" in erro["mensagem"]
    assert erro["data_entrega_anterior"] == primeira.json()["data_entrega"]
    assert erro["registrada_por"] == "Rosângela"

    historico = cliente.get(
        f"/familias/{familia_maria.id_familia}/entregas", headers=cabecalho_voluntaria
    )
    assert len(historico.json()) == 1


def test_entrega_sincronizada_depois_de_uso_offline(cliente, cabecalho_voluntaria, familia_maria):
    resposta = cliente.post(
        "/entregas",
        headers=cabecalho_voluntaria,
        json={
            "id_familia": familia_maria.id_familia,
            "data_entrega": "2026-02-06T10:02:00-03:00",
            "origem_registro": "offline",
        },
    )
    assert resposta.status_code == 201
    assert resposta.json()["data_entrega"] == "06/02/2026"
    assert resposta.json()["origem_registro"] == "offline"


def test_recusa_data_de_entrega_no_futuro(cliente, cabecalho_voluntaria, familia_maria):
    resposta = cliente.post(
        "/entregas",
        headers=cabecalho_voluntaria,
        json={"id_familia": familia_maria.id_familia, "data_entrega": "2099-01-01T10:00:00-03:00"},
    )
    assert resposta.status_code == 422


def test_entrega_para_familia_inativa_retorna_422(cliente, cabecalho_voluntaria, familia_inativa):
    resposta = cliente.post(
        "/entregas", headers=cabecalho_voluntaria, json={"id_familia": familia_inativa.id_familia}
    )
    assert resposta.status_code == 422


def test_entrega_para_familia_inexistente_retorna_404(cliente, cabecalho_voluntaria):
    resposta = cliente.post("/entregas", headers=cabecalho_voluntaria, json={"id_familia": 999})
    assert resposta.status_code == 404
