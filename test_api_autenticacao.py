"""Testes de integração do login, da sessão e do controle de acesso (RF01 / RNF01 / RNF02)."""

from sqlalchemy import select

from app.models import Usuario
from tests.conftest import SENHA_TESTE, fazer_login


def test_login_valido_retorna_token(cliente, voluntaria):
    resposta = cliente.post(
        "/auth/login", json={"email": voluntaria.email, "senha": SENHA_TESTE}
    )
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["access_token"]
    assert corpo["perfil"] == "voluntaria"


def test_login_invalido_tem_mensagem_generica(cliente, voluntaria):
    senha_errada = cliente.post(
        "/auth/login", json={"email": voluntaria.email, "senha": "Errada123"}
    )
    email_inexistente = cliente.post(
        "/auth/login", json={"email": "ninguem@exemplo.org", "senha": "Errada123"}
    )
    assert senha_errada.status_code == email_inexistente.status_code == 401
    assert senha_errada.json() == email_inexistente.json() == {"mensagem": "E-mail ou senha inválidos."}


def test_sexta_tentativa_e_bloqueada_mesmo_com_senha_correta(cliente, voluntaria):
    for _ in range(5):
        cliente.post("/auth/login", json={"email": voluntaria.email, "senha": "Errada123"})
    resposta = cliente.post(
        "/auth/login", json={"email": voluntaria.email, "senha": SENHA_TESTE}
    )
    assert resposta.status_code == 429


def test_usuario_inativo_nao_entra(cliente, sessao, voluntaria):
    voluntaria.ativo = False
    sessao.commit()
    resposta = cliente.post(
        "/auth/login", json={"email": voluntaria.email, "senha": SENHA_TESTE}
    )
    assert resposta.status_code == 401


def test_endpoint_protegido_sem_token_retorna_401(cliente):
    assert cliente.get("/familias", params={"q": "Maria"}).status_code == 401
    assert cliente.post("/entregas", json={"id_familia": 1}).status_code == 401


def test_token_invalido_retorna_401(cliente):
    resposta = cliente.get("/auth/eu", headers={"Authorization": "Bearer token-falso"})
    assert resposta.status_code == 401


def test_voluntaria_nao_acessa_rotas_da_administradora(cliente, cabecalho_voluntaria):
    assert cliente.get("/usuarios", headers=cabecalho_voluntaria).status_code == 403
    resposta = cliente.post(
        "/usuarios",
        headers=cabecalho_voluntaria,
        json={"nome": "Nova", "email": "nova@exemplo.org", "senha": "SenhaNova123"},
    )
    assert resposta.status_code == 403


def test_administradora_cria_usuario_com_senha_em_hash(cliente, sessao, cabecalho_admin):
    resposta = cliente.post(
        "/usuarios",
        headers=cabecalho_admin,
        json={"nome": "Cláudia", "email": "Claudia@Exemplo.org", "senha": "SenhaNova123"},
    )
    assert resposta.status_code == 201
    assert "senha" not in resposta.text

    usuario = sessao.scalar(select(Usuario).where(Usuario.email == "claudia@exemplo.org"))
    assert usuario.senha_hash.startswith("$2b$")
    assert "SenhaNova123" not in usuario.senha_hash


def test_logout_invalida_o_token(cliente, voluntaria):
    cabecalho = fazer_login(cliente, voluntaria.email)
    assert cliente.get("/auth/eu", headers=cabecalho).status_code == 200

    assert cliente.post("/auth/logout", headers=cabecalho).status_code == 204
    assert cliente.get("/auth/eu", headers=cabecalho).status_code == 401


def test_erros_nao_expoem_detalhes_tecnicos(cliente, cabecalho_voluntaria):
    resposta = cliente.get("/familias/999", headers=cabecalho_voluntaria)
    assert resposta.status_code == 404
    texto = resposta.text.lower()
    assert "traceback" not in texto and "select" not in texto and "sqlalchemy" not in texto


def test_respostas_incluem_cabecalhos_de_seguranca(cliente):
    resposta = cliente.get("/saude")
    assert resposta.status_code == 200
    assert resposta.headers["X-Content-Type-Options"] == "nosniff"
    assert resposta.headers["X-Frame-Options"] == "DENY"
