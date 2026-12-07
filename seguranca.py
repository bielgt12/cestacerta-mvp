"""Hash de senhas (bcrypt) e tokens de sessão (JWT)."""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

from app.config import configuracoes

ALGORITMO_JWT = "HS256"

# bcrypt com salt aleatório e fator de custo 12. Hash é de mão única:
# permite comparar a senha digitada, mas não permite recuperar a original.
_hasher = PasswordHash((BcryptHasher(rounds=12),))


def gerar_hash_senha(senha: str) -> str:
    return _hasher.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    return _hasher.verify(senha, senha_hash)


def criar_token(id_usuario: int, perfil: str, token_versao: int) -> tuple[str, datetime]:
    expira_em = datetime.now(timezone.utc) + timedelta(hours=configuracoes.jwt_expira_horas)
    conteudo = {
        "sub": str(id_usuario),
        "perfil": perfil,
        "ver": token_versao,
        "exp": expira_em,
    }
    token = jwt.encode(conteudo, configuracoes.jwt_secret, algorithm=ALGORITMO_JWT)
    return token, expira_em


def ler_token(token: str) -> dict:
    """Lança jwt.PyJWTError se o token for inválido ou estiver expirado."""
    return jwt.decode(token, configuracoes.jwt_secret, algorithms=[ALGORITMO_JWT])
