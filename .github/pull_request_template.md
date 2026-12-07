## O que esta mudança faz

<!-- Descreva em poucas linhas. -->

## Requisitos relacionados

<!-- Ex.: RF04, RF05, RNF04 -->

## Como foi testado

- [ ] Testes automatizados passando no CI (pytest e build da PWA)
- [ ] Testado manualmente no celular (quando houver mudança de tela)

## Checklist de revisão

- [ ] Regras de negócio ficam na camada de serviços, não nas rotas nem nas telas
- [ ] Entradas validadas no servidor (Pydantic) e consultas pelo SQLAlchemy (sem SQL concatenado)
- [ ] Nenhuma senha, chave ou dado pessoal real no código ou nos testes
- [ ] Telas mantêm botões de 48px ou mais, contraste AA e alertas com texto + ícone + cor
- [ ] Mensagens de erro em linguagem simples, sem detalhes técnicos
