from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import obter_sessao
from app.dependencias import usuario_autenticado
from app.models import Usuario
from app.schemas import EntregaCriar, EntregaSaida
from app.servicos import entregas

router = APIRouter(prefix="/entregas", tags=["Entregas"])


@router.post("", response_model=EntregaSaida, status_code=status.HTTP_201_CREATED)
def registrar_entrega(
    dados: EntregaCriar,
    usuario: Usuario = Depends(usuario_autenticado),
    sessao: Session = Depends(obter_sessao),
):
    return entregas.registrar(sessao, dados, usuario)
