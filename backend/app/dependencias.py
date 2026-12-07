"""Autenticação e autorização verificadas no servidor, em cada endpoint protegido."""

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import repositorios
from app.database import obter_sessao
from app.excecoes import AcessoNegado, NaoAutenticado
from app.models import Usuario
from app.seguranca import ler_token

_esquema_bearer = HTTPBearer(auto_error=False)


def usuario_autenticado(
    credenciais: HTTPAuthorizationCredentials | None = Depends(_esquema_bearer),
    sessao: Session = Depends(obter_sessao),
) -> Usuario:
    if credenciais is None:
        raise NaoAutenticado()
    try:
        conteudo = ler_token(credenciais.credentials)
        id_usuario = int(conteudo["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise NaoAutenticado() from None

    usuario = repositorios.usuario_por_id(sessao, id_usuario)
    if usuario is None or not usuario.ativo or usuario.token_versao != conteudo.get("ver"):
        raise NaoAutenticado()
    return usuario


def somente_administradora(usuario: Usuario = Depends(usuario_autenticado)) -> Usuario:
    if usuario.perfil != "administradora":
        raise AcessoNegado()
    return usuario
