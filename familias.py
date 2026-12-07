"""Cadastro, busca e ficha das famílias (RF02 / RF03)."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import repositorios
from app.excecoes import Conflito, NaoEncontrado, RegraViolada
from app.models import Entrega, Familia, Membro
from app.schemas import (
    FamiliaCriar,
    FamiliaFicha,
    FamiliaResumo,
    FamiliaSincronizacao,
    MembroSaida,
)
from app.utils import (
    agora_local,
    formatar_data,
    mascarar_cpf,
    mascarar_nis,
    mes_referencia,
    resumo_documento,
    somente_digitos,
)

MINIMO_LETRAS_BUSCA = 3


def cadastrar(sessao: Session, dados: FamiliaCriar) -> Familia:
    if dados.cpf_responsavel and repositorios.familia_por_cpf(sessao, dados.cpf_responsavel):
        raise Conflito("Já existe uma família cadastrada com este CPF.")
    if dados.nis and repositorios.familia_por_nis(sessao, dados.nis):
        raise Conflito("Já existe uma família cadastrada com este NIS.")

    familia = Familia(
        nome_responsavel=dados.nome_responsavel,
        cpf_responsavel=dados.cpf_responsavel,
        nis=dados.nis,
        telefone=dados.telefone,
        endereco=dados.endereco,
        renda_familiar=dados.renda_familiar,
        situacao="ativa",
        membros=[
            Membro(nome=m.nome, data_nascimento=m.data_nascimento, parentesco=m.parentesco)
            for m in dados.membros
        ],
    )
    sessao.add(familia)
    try:
        sessao.commit()
    except IntegrityError:
        sessao.rollback()
        raise Conflito("Já existe uma família cadastrada com este CPF ou NIS.") from None
    return familia


def _situacao_do_mes(familia: Familia, ultima: Entrega | None) -> tuple[bool, str | None]:
    if ultima is None:
        return False, None
    recebeu = ultima.mes_referencia == mes_referencia(agora_local())
    return recebeu, formatar_data(ultima.data_entrega)


def _total_membros(familia: Familia) -> int:
    # O responsável conta como membro mesmo que não tenha sido listado.
    return max(len(familia.membros), 1)


def montar_resumo(familia: Familia, ultima: Entrega | None) -> FamiliaResumo:
    recebeu, data_ultima = _situacao_do_mes(familia, ultima)
    return FamiliaResumo(
        id_familia=familia.id_familia,
        nome_responsavel=familia.nome_responsavel,
        cpf_mascarado=mascarar_cpf(familia.cpf_responsavel),
        nis_mascarado=mascarar_nis(familia.nis),
        situacao=familia.situacao,
        total_membros=_total_membros(familia),
        recebeu_no_mes=recebeu,
        data_ultima_entrega=data_ultima,
    )


def buscar(sessao: Session, termo: str) -> list[FamiliaResumo]:
    termo = termo.strip()
    digitos = somente_digitos(termo)
    parece_documento = len(digitos) == 11 and not any(c.isalpha() for c in termo)

    if parece_documento:
        familias = repositorios.familias_por_documento(sessao, digitos)
    elif len(termo) >= MINIMO_LETRAS_BUSCA and not digitos:
        familias = repositorios.familias_por_nome(sessao, termo)
    else:
        raise RegraViolada("Digite o CPF ou NIS completo, ou pelo menos 3 letras do nome.")

    ultimas = repositorios.ultimas_entregas(sessao, [f.id_familia for f in familias])
    return [montar_resumo(f, ultimas.get(f.id_familia)) for f in familias]


def obter_ficha(sessao: Session, id_familia: int) -> FamiliaFicha:
    familia = repositorios.familia_por_id(sessao, id_familia)
    if familia is None:
        raise NaoEncontrado("Família não encontrada.")
    ultima = repositorios.ultimas_entregas(sessao, [id_familia]).get(id_familia)
    resumo = montar_resumo(familia, ultima)
    return FamiliaFicha(
        **resumo.model_dump(),
        endereco=familia.endereco,
        membros=[MembroSaida.model_validate(m) for m in familia.membros],
    )


def dados_para_sincronizacao(sessao: Session) -> list[FamiliaSincronizacao]:
    """Lista baixada pela PWA no início da distribuição, para busca sem internet."""
    familias = repositorios.familias_ativas(sessao)
    ultimas = repositorios.ultimas_entregas(sessao, [f.id_familia for f in familias])
    resultado = []
    for familia in familias:
        recebeu, data_ultima = _situacao_do_mes(familia, ultimas.get(familia.id_familia))
        resultado.append(
            FamiliaSincronizacao(
                id_familia=familia.id_familia,
                nome_responsavel=familia.nome_responsavel,
                cpf_mascarado=mascarar_cpf(familia.cpf_responsavel),
                cpf_resumo=resumo_documento(familia.cpf_responsavel),
                nis_resumo=resumo_documento(familia.nis),
                situacao=familia.situacao,
                total_membros=_total_membros(familia),
                recebeu_no_mes=recebeu,
                data_ultima_entrega=data_ultima,
            )
        )
    return resultado
