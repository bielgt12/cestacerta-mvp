"""Registro de entregas com bloqueio de duplicidade no mês (RF04 / RF05 / RF06)."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import repositorios
from app.excecoes import Conflito, NaoEncontrado, RegraViolada
from app.models import Entrega, Familia, Usuario
from app.schemas import EntregaCriar, EntregaSaida
from app.utils import agora_local, formatar_data, formatar_hora, mes_referencia, para_horario_local

MENSAGEM_DUPLICIDADE = "Esta família já recebeu a cesta neste mês. Entrega não registrada."


def _erro_duplicidade(anterior: Entrega) -> Conflito:
    return Conflito(
        MENSAGEM_DUPLICIDADE,
        data_entrega_anterior=formatar_data(anterior.data_entrega),
        hora_entrega_anterior=formatar_hora(anterior.data_entrega),
        registrada_por=anterior.usuario.nome,
    )


def montar_saida(entrega: Entrega, familia: Familia) -> EntregaSaida:
    return EntregaSaida(
        id_entrega=entrega.id_entrega,
        id_familia=familia.id_familia,
        nome_responsavel=familia.nome_responsavel,
        data_entrega=formatar_data(entrega.data_entrega),
        hora_entrega=formatar_hora(entrega.data_entrega),
        mes_referencia=entrega.mes_referencia,
        origem_registro=entrega.origem_registro,
        registrada_por=entrega.usuario.nome,
    )


def registrar(sessao: Session, dados: EntregaCriar, usuario: Usuario) -> EntregaSaida:
    familia = repositorios.familia_por_id(sessao, dados.id_familia)
    if familia is None:
        raise NaoEncontrado("Família não encontrada.")
    if familia.situacao != "ativa":
        raise RegraViolada("Família inativa não pode receber entregas.")

    momento = para_horario_local(dados.data_entrega) if dados.data_entrega else agora_local()
    mes = mes_referencia(momento)

    # Regra central do MVP: uma entrega por família por mês de referência.
    anterior = repositorios.entrega_do_mes(sessao, familia.id_familia, mes)
    if anterior is not None:
        raise _erro_duplicidade(anterior)

    entrega = Entrega(
        id_familia=familia.id_familia,
        id_usuario=usuario.id_usuario,
        data_entrega=momento,
        mes_referencia=mes,
        inicio_atendimento=dados.inicio_atendimento,
        origem_registro=dados.origem_registro,
    )
    entrega.usuario = usuario
    sessao.add(entrega)
    try:
        sessao.commit()
    except IntegrityError:
        # Duas voluntárias registraram ao mesmo tempo: o banco recusa a segunda.
        sessao.rollback()
        anterior = repositorios.entrega_do_mes(sessao, familia.id_familia, mes)
        if anterior is not None:
            raise _erro_duplicidade(anterior) from None
        raise
    return montar_saida(entrega, familia)


def historico(sessao: Session, id_familia: int) -> list[EntregaSaida]:
    familia = repositorios.familia_por_id(sessao, id_familia)
    if familia is None:
        raise NaoEncontrado("Família não encontrada.")
    return [montar_saida(e, familia) for e in repositorios.entregas_da_familia(sessao, id_familia)]
