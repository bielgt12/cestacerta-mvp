"""Erros de negócio convertidos em respostas HTTP padronizadas, sem detalhes técnicos."""


class ErroDeNegocio(Exception):
    status_code = 400

    def __init__(self, mensagem: str, headers: dict[str, str] | None = None, **detalhes):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.headers = headers
        self.detalhes = detalhes


class NaoAutenticado(ErroDeNegocio):
    status_code = 401

    def __init__(self, mensagem: str = "Sessão inválida ou expirada. Faça login novamente."):
        super().__init__(mensagem, headers={"WWW-Authenticate": "Bearer"})


class AcessoNegado(ErroDeNegocio):
    status_code = 403

    def __init__(self, mensagem: str = "Acesso não permitido para este perfil."):
        super().__init__(mensagem)


class NaoEncontrado(ErroDeNegocio):
    status_code = 404


class Conflito(ErroDeNegocio):
    status_code = 409


class RegraViolada(ErroDeNegocio):
    status_code = 422


class MuitasTentativas(ErroDeNegocio):
    status_code = 429
