"""Login, encerramento de sessão e bloqueio de tentativas repetidas (RF01 / RNF01)."""

from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app import repositorios
from app.excecoes import Conflito, MuitasTentativas, NaoAutenticado
from app.models import Usuario
from app.schemas import SessaoSaida, UsuarioCriar
from app.seguranca import criar_token, gerar_hash_senha, verificar_senha

MAX_TENTATIVAS = 5
JANELA_BLOQUEIO = timedelta(minutes=15)
MENSAGEM_LOGIN_INVALIDO = "E-mail ou senha inválidos."


class LimitadorDeTentativas:
    """Bloqueia o e-mail por 15 minutos após 5 tentativas incorretas.

    Mantido em memória: suficiente para uma única instância da API no MVP.
    """

    def __init__(self) -> None:
        self._falhas: dict[str, list[datetime]] = defaultdict(list)

    def _recentes(self, email: str, agora: datetime) -> list[datetime]:
        recentes = [momento for momento in self._falhas[email] if agora - momento < JANELA_BLOQUEIO]
        self._falhas[email] = recentes
        return recentes

    def bloqueado(self, email: str, agora: datetime) -> bool:
        return len(self._recentes(email, agora)) >= MAX_TENTATIVAS

    def registrar_falha(self, email: str, agora: datetime) -> None:
        self._falhas[email].append(agora)

    def limpar(self, email: str) -> None:
        self._falhas.pop(email, None)

    def limpar_tudo(self) -> None:
        self._falhas.clear()


limitador = LimitadorDeTentativas()
_hash_ficticio: str | None = None


def _comparar_com_hash_ficticio(senha: str) -> None:
    """Gasta o mesmo tempo quando o e-mail não existe, para não revelar quem está cadastrado."""
    global _hash_ficticio
    if _hash_ficticio is None:
        _hash_ficticio = gerar_hash_senha("senha-ficticia-para-comparacao-1")
    verificar_senha(senha, _hash_ficticio)


def autenticar(sessao: Session, email: str, senha: str) -> SessaoSaida:
    email = email.strip().lower()
    agora = datetime.now(timezone.utc)

    if limitador.bloqueado(email, agora):
        raise MuitasTentativas(
            "Muitas tentativas incorretas. Aguarde 15 minutos e tente novamente."
        )

    usuario = repositorios.usuario_por_email(sessao, email)
    if usuario is None:
        _comparar_com_hash_ficticio(senha)
        senha_correta = False
    else:
        senha_correta = verificar_senha(senha, usuario.senha_hash)

    if usuario is None or not senha_correta or not usuario.ativo:
        limitador.registrar_falha(email, agora)
        raise NaoAutenticado(MENSAGEM_LOGIN_INVALIDO)

    limitador.limpar(email)
    token, expira_em = criar_token(usuario.id_usuario, usuario.perfil, usuario.token_versao)
    return SessaoSaida(
        access_token=token, nome=usuario.nome, perfil=usuario.perfil, expira_em=expira_em
    )


def encerrar_sessao(sessao: Session, usuario: Usuario) -> None:
    """Invalida todos os tokens já emitidos para o usuário."""
    usuario.token_versao += 1
    sessao.commit()


def criar_usuario(sessao: Session, dados: UsuarioCriar) -> Usuario:
    if repositorios.usuario_por_email(sessao, dados.email):
        raise Conflito("Já existe um usuário com este e-mail.")
    usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=gerar_hash_senha(dados.senha),
        perfil=dados.perfil,
        ativo=True,
        token_versao=0,
    )
    sessao.add(usuario)
    sessao.commit()
    return usuario
