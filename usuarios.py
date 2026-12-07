from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app import repositorios
from app.database import obter_sessao
from app.dependencias import somente_administradora
from app.models import Usuario
from app.schemas import UsuarioCriar, UsuarioSaida
from app.servicos import autenticacao

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.post("", response_model=UsuarioSaida, status_code=status.HTTP_201_CREATED)
def criar_usuario(
    dados: UsuarioCriar,
    _: Usuario = Depends(somente_administradora),
    sessao: Session = Depends(obter_sessao),
):
    return autenticacao.criar_usuario(sessao, dados)


@router.get("", response_model=list[UsuarioSaida])
def listar_usuarios(
    _: Usuario = Depends(somente_administradora), sessao: Session = Depends(obter_sessao)
):
    return repositorios.listar_usuarios(sessao)
