"""Cria a primeira administradora a partir de variáveis de ambiente.

Uso:  python -m app.seed
Requer ADMIN_NOME, ADMIN_EMAIL e ADMIN_SENHA definidos no ambiente (nunca no código).
Com CARREGAR_DADOS_DEMO=1 e DEMO_SENHA_VOLUNTARIAS, carrega também dados fictícios de demonstração.
"""

import os
import sys

from app import dados_demo
from app.database import Base, SessaoLocal, engine
from app.excecoes import Conflito
from app.schemas import UsuarioCriar
from app.servicos.autenticacao import criar_usuario


def main() -> int:
    nome, email, senha = (os.getenv(v) for v in ("ADMIN_NOME", "ADMIN_EMAIL", "ADMIN_SENHA"))
    if not (nome and email and senha):
        print("Defina ADMIN_NOME, ADMIN_EMAIL e ADMIN_SENHA antes de executar.")
        return 1

    Base.metadata.create_all(bind=engine)
    with SessaoLocal() as sessao:
        try:
            criar_usuario(
                sessao,
                UsuarioCriar(nome=nome, email=email, senha=senha, perfil="administradora"),
            )
            print("Administradora criada com sucesso.")
        except Conflito:
            print("Administradora já cadastrada.")

        if os.getenv("CARREGAR_DADOS_DEMO") == "1":
            if dados_demo.carregar(sessao):
                print("Dados fictícios de demonstração carregados.")
            else:
                print("Banco já possui famílias; dados de demonstração não foram carregados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
