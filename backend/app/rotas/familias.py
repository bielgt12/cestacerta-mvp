from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import obter_sessao
from app.dependencias import usuario_autenticado
from app.models import Usuario
from app.schemas import (
    EntregaSaida,
    FamiliaCriar,
    FamiliaFicha,
    FamiliaResumo,
    FamiliaSincronizacao,
)
from app.servicos import entregas, familias

router = APIRouter(prefix="/familias", tags=["Famílias"])


@router.post("", response_model=FamiliaFicha, status_code=status.HTTP_201_CREATED)
def cadastrar_familia(
    dados: FamiliaCriar,
    _: Usuario = Depends(usuario_autenticado),
    sessao: Session = Depends(obter_sessao),
):
    familia = familias.cadastrar(sessao, dados)
    return familias.obter_ficha(sessao, familia.id_familia)


@router.get("", response_model=list[FamiliaResumo])
def buscar_familias(
    q: str = Query(min_length=1, max_length=100, description="CPF, NIS ou parte do nome"),
    _: Usuario = Depends(usuario_autenticado),
    sessao: Session = Depends(obter_sessao),
):
    return familias.buscar(sessao, q)


@router.get("/sincronizacao", response_model=list[FamiliaSincronizacao])
def familias_para_uso_offline(
    _: Usuario = Depends(usuario_autenticado), sessao: Session = Depends(obter_sessao)
):
    return familias.dados_para_sincronizacao(sessao)


@router.get("/{id_familia}", response_model=FamiliaFicha)
def ficha_da_familia(
    id_familia: int,
    _: Usuario = Depends(usuario_autenticado),
    sessao: Session = Depends(obter_sessao),
):
    return familias.obter_ficha(sessao, id_familia)


@router.get("/{id_familia}/entregas", response_model=list[EntregaSaida])
def historico_de_entregas(
    id_familia: int,
    _: Usuario = Depends(usuario_autenticado),
    sessao: Session = Depends(obter_sessao),
):
    return entregas.historico(sessao, id_familia)
