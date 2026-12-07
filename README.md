# CestaCerta – MVP

Sistema para controle da distribuição de cestas básicas da **Associação Comunitária de Moradores do Jardim Esperança**.

[![CI](https://github.com/bielgt12/cestacerta-mvp/actions/workflows/ci.yml/badge.svg)](https://github.com/bielgt12/cestacerta-mvp/actions/workflows/ci.yml)

## Problema

O cadastro das famílias e as entregas mensais de cestas são controlados em cadernos e fichas de papel. Isso gera
entregas duplicadas, famílias sem atendimento, filas longas e falta de dados para prestar contas aos doadores.

## Solução (MVP)

| Requisito | Funcionalidade |
|-----------|----------------|
| RF01 | Login por e-mail e senha, com perfis voluntária e administradora |
| RF02 | Cadastro de famílias com validação de CPF/NIS |
| RF03 | Busca por CPF, NIS ou nome, com CPF mascarado |
| RF04 | Registro da entrega em até 3 toques |
| RF05 | Bloqueio automático de segunda entrega no mesmo mês, com data da anterior |
| RF06 | Funcionamento sem internet (PWA + IndexedDB) com sincronização automática |

Fora do escopo desta versão: controle de estoque e doações (RF07) e relatório mensal (RF08).

## ODS

**ODS 2 – Fome Zero e Agricultura Sustentável**, meta 2.1: garantir que cada cesta chegue a uma família diferente a cada mês.

## Arquitetura

Cliente-servidor com back-end monolítico em camadas:

```
PWA Angular  ──HTTP/JSON──►  API FastAPI
(telas, cache offline)       ├── rotas       (validação e autenticação)
                             ├── serviços    (regras de negócio)
                             └── repositórios (acesso a dados) ──► PostgreSQL
```

A regra "uma entrega por família por mês" é aplicada no serviço de entregas e reforçada pela restrição
`UNIQUE(id_familia, mes_referencia)` no banco.

## Tecnologias

- **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, PyJWT, pwdlib (bcrypt)
- **Banco:** PostgreSQL (produção) e SQLite (desenvolvimento e testes)
- **Front-end:** Angular 22 (PWA com service worker), Dexie (IndexedDB)
- **Testes:** pytest e HTTPX (unitários e de integração)
- **CI:** GitHub Actions (testes da API e build da PWA a cada push e Pull Request)

## Estrutura do repositório

```
backend/    API FastAPI (app/) e testes (tests/unitarios, tests/integracao)
frontend/   PWA Angular
docs/       protótipo, roteiro de validação e registros de feedback
.github/    workflow de CI e modelo de Pull Request
```

## Como executar

### API

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # preencha JWT_SECRET e os dados da administradora
python -m app.seed              # cria a primeira administradora
uvicorn app.main:app --reload   # http://localhost:8000/docs
```

### PWA

```bash
cd frontend
npm install
npm start                       # http://localhost:4200
```

## Testes

```bash
cd backend
pytest -v
```

Os testes cobrem: validação de CPF, hash de senha, token de sessão, login e bloqueio após 5 tentativas,
controle de acesso por perfil, cadastro e busca de famílias, proteção contra injeção de SQL e XSS,
registro de entrega, bloqueio de duplicidade e sincronização de entregas feitas sem internet.

## Publicação (deploy)

O arquivo `render.yaml` descreve a infraestrutura no [Render](https://render.com) (plano gratuito):

| Recurso | Tipo | Endereço |
|---------|------|----------|
| `cestacerta` | Site estático (PWA) | https://cestacerta.onrender.com |
| `cestacerta-api` | Web service (FastAPI) | https://cestacerta-api.onrender.com |
| `cestacerta-db` | PostgreSQL | interno |

No Render: **New → Blueprint → este repositório**, e preencha `ADMIN_NOME`, `ADMIN_EMAIL`, `ADMIN_SENHA` e
`DEMO_SENHA_VOLUNTARIAS`. Com `CARREGAR_DADOS_DEMO=1`, a API cria famílias e voluntárias **fictícias** para demonstração.

O monitoramento usa o endpoint `GET /saude` da API (health check do Render e verificação externa a cada 5 minutos).

## Segurança

- Senhas armazenadas somente como hash bcrypt (custo 12), nunca em texto limpo
- Sessão por token JWT com expiração de 8 horas e invalidação no logout
- Bloqueio de 15 minutos após 5 tentativas de login incorretas
- Autorização verificada no servidor em cada endpoint
- Consultas parametrizadas (SQLAlchemy) e validação de entrada (Pydantic)
- CPF mascarado nas telas; a PWA guarda apenas o hash do CPF para a busca offline
- Segredos em variáveis de ambiente (`.env` fora do repositório)

## Fluxo de trabalho

Cada funcionalidade é desenvolvida em uma branch própria e integrada por Pull Request, que só é aceito com o
CI verde. Veja o modelo em `.github/pull_request_template.md`.

## Licença

MIT
