"""Configurações lidas de variáveis de ambiente (nenhum segredo fica no código)."""

import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo

CHAVE_DESENVOLVIMENTO = "chave-de-desenvolvimento-troque-em-producao-0001"

FUSO_HORARIO = ZoneInfo("America/Sao_Paulo")


@dataclass(frozen=True)
class Configuracoes:
    database_url: str
    jwt_secret: str
    jwt_expira_horas: int
    cors_origem: list[str]
    ambiente: str

    @property
    def producao(self) -> bool:
        return self.ambiente == "producao"


def normalizar_url_banco(url: str) -> str:
    """Provedores de nuvem (ex.: Render) entregam postgres:// ou postgresql://;
    o SQLAlchemy precisa do nome do driver psycopg 3."""
    for prefixo in ("postgres://", "postgresql://"):
        if url.startswith(prefixo):
            return "postgresql+psycopg://" + url[len(prefixo):]
    return url


def carregar_configuracoes() -> Configuracoes:
    config = Configuracoes(
        database_url=normalizar_url_banco(os.getenv("DATABASE_URL", "sqlite:///./cestacerta.db")),
        jwt_secret=os.getenv("JWT_SECRET") or CHAVE_DESENVOLVIMENTO,
        jwt_expira_horas=int(os.getenv("JWT_EXPIRA_HORAS", "8")),
        cors_origem=[
            origem.strip()
            for origem in os.getenv("CORS_ORIGEM", "http://localhost:4200").split(",")
            if origem.strip()
        ],
        ambiente=os.getenv("AMBIENTE", "desenvolvimento"),
    )
    if config.producao and (
        config.jwt_secret == CHAVE_DESENVOLVIMENTO or len(config.jwt_secret) < 32
    ):
        raise RuntimeError("Defina JWT_SECRET com pelo menos 32 caracteres em produção.")
    return config


configuracoes = carregar_configuracoes()
