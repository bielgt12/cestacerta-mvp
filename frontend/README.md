# CestaCerta – PWA (Angular)

Interface usada pelas voluntárias no celular durante a distribuição das cestas.

## Executar em desenvolvimento

```bash
npm install
npm start
```

Abra `http://localhost:4200`. A API precisa estar rodando em `http://localhost:8000`
(veja `../backend`). O endereço da API fica em `src/environments/`.

## Build de produção

```bash
npm run build
```

Os arquivos ficam em `dist/cestacerta/browser`, prontos para hospedagem estática
(Netlify, Cloudflare Pages). O arquivo `public/_headers` define a política de segurança de conteúdo (CSP).

## Estrutura

- `src/app/paginas/` – telas: login, busca (Tela 1), ficha (Tela 2) e resultado (Tela 3)
- `src/app/nucleo/` – comunicação com a API, sessão, modo offline (IndexedDB) e ícones
- `ngsw-config.json` – cache do service worker para abrir sem internet
