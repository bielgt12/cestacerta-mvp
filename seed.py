"""Cria a primeira administradora a partir de variáveis de ambiente.

Uso:  python -m app.seed
Requer ADMIN_NOME, ADMIN_EMAIL e ADMIN_SENHA definidos no ambiente (nunca no código).
"""

import os
import sys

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
        except Conflito:
            print("Administradora já cadastrada.")
            return 0
    print("Administradora criada com sucesso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
