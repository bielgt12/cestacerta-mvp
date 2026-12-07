"""Ponto de entrada da API CestaCerta."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import configuracoes
from app.database import Base, engine
from app.excecoes import ErroDeNegocio
from app.rotas import autenticacao, entregas, familias, usuarios

registro = logging.getLogger("cestacerta")


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    # MVP: cria as tabelas na inicialização. Migrações versionadas (Alembic) na próxima iteração.
    Base.metadata.create_all(bind=engine)
    yield


def _mensagem_validacao(erro: dict) -> dict:
    campo = ".".join(str(parte) for parte in erro.get("loc", ()) if parte != "body")
    mensagem = str(erro.get("msg", "Valor inválido.")).removeprefix("Value error, ")
    return {"campo": campo, "mensagem": mensagem}


def registrar_tratadores_de_erro(app: FastAPI) -> None:
    @app.exception_handler(ErroDeNegocio)
    async def erro_de_negocio(_: Request, erro: ErroDeNegocio):
        return JSONResponse(
            status_code=erro.status_code,
            content={"mensagem": erro.mensagem, **erro.detalhes},
            headers=erro.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def erro_de_validacao(_: Request, erro: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "mensagem": "Dados inválidos. Confira os campos informados.",
                "erros": [_mensagem_validacao(e) for e in erro.errors()],
            },
        )

    @app.exception_handler(Exception)
    async def erro_inesperado(_: Request, erro: Exception):
        # O detalhe técnico fica só no log do servidor, nunca na resposta.
        registro.exception("Erro inesperado", exc_info=erro)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"mensagem": "Não foi possível concluir a operação. Tente novamente."},
        )


def criar_app() -> FastAPI:
    app = FastAPI(
        title="CestaCerta API",
        description="MVP de controle da distribuição de cestas básicas.",
        version="1.0.0",
        lifespan=ciclo_de_vida,
        docs_url=None if configuracoes.producao else "/docs",
        redoc_url=None,
        openapi_url=None if configuracoes.producao else "/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=configuracoes.cors_origem,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def cabecalhos_de_seguranca(request: Request, chamar_proximo):
        resposta = await chamar_proximo(request)
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        resposta.headers["Cache-Control"] = "no-store"
        return resposta

    registrar_tratadores_de_erro(app)

    @app.get("/saude", tags=["Infraestrutura"])
    def saude():
        """Usado para "acordar" a API antes de cada distribuição."""
        return {"status": "ok"}

    app.include_router(autenticacao.router)
    app.include_router(usuarios.router)
    app.include_router(familias.router)
    app.include_router(entregas.router)
    return app


app = criar_app()
