"""Testes unitários do hash de senha e do token de sessão."""

import jwt
import pytest

from app.seguranca import criar_token, gerar_hash_senha, ler_token, verificar_senha


def test_hash_nao_guarda_a_senha_em_texto_limpo():
    senha_hash = gerar_hash_senha("SenhaSegura123")
    assert "SenhaSegura123" not in senha_hash
    assert senha_hash.startswith("$2b$12$")  # bcrypt com custo 12


def test_hash_usa_salt_aleatorio():
    assert gerar_hash_senha("SenhaSegura123") != gerar_hash_senha("SenhaSegura123")


def test_verificar_senha():
    senha_hash = gerar_hash_senha("SenhaSegura123")
    assert verificar_senha("SenhaSegura123", senha_hash)
    assert not verificar_senha("SenhaErrada123", senha_hash)


def test_token_carrega_usuario_perfil_e_versao():
    token, _ = criar_token(7, "voluntaria", 3)
    conteudo = ler_token(token)
    assert conteudo["sub"] == "7"
    assert conteudo["perfil"] == "voluntaria"
    assert conteudo["ver"] == 3


def test_token_adulterado_e_recusado():
    token, _ = criar_token(7, "voluntaria", 0)
    with pytest.raises(jwt.PyJWTError):
        ler_token(token[:-2] + "xx")
