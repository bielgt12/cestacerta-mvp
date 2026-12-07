from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import obter_sessao
from app.dependencias import usuario_autenticado
from app.models import Usuario
from app.schemas import LoginEntrada, SessaoSaida, UsuarioSaida
from app.servicos import autenticacao

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=SessaoSaida)
def login(dados: LoginEntrada, sessao: Session = Depends(obter_sessao)):
    return autenticacao.autenticar(sessao, dados.email, dados.senha)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    usuario: Usuario = Depends(usuario_autenticado), sessao: Session = Depends(obter_sessao)
):
    autenticacao.encerrar_sessao(sessao, usuario)


@router.get("/eu", response_model=UsuarioSaida)
def usuario_logado(usuario: Usuario = Depends(usuario_autenticado)):
    return usuario
