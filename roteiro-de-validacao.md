# Roteiro de validação em campo

Duas rodadas de teste de usabilidade com o contato da Associação Comunitária de Moradores do Jardim Esperança.
Use somente dados fictícios. A participante assina o termo de consentimento antes do teste.

## Preparação

- Versão do MVP publicada (anote a tag ou o commit testado)
- Celular Android da participante, no pátio da sede, com a rede móvel do local
- Base de homologação com famílias fictícias (ex.: Maria da Silva Souza, Maria Aparecida Lima)
- Ficha de observação impressa e cronômetro

## Tarefas

| Tarefa | Objetivo apresentado | Resultado esperado | Meta |
|--------|----------------------|--------------------|------|
| 1 | "Encontre a família de Maria e veja se ela pode receber neste mês." | Abre a ficha de Maria da Silva Souza | até 60 s, sem ajuda |
| 2 | "Registre que essa família recebeu a cesta de março." | Tela "Entrega registrada" | até 30 s e 3 toques |
| 3 | "Tente registrar a entrega de Maria Aparecida Lima e diga o que faria." | Explica que já recebeu e não entrega outra cesta | compreensão em até 30 s |
| Extra (rodada 2) | Repetir a tarefa 2 com o celular em modo avião | Tela "Entrega salva sem internet" e envio ao reconectar | sem ajuda |

## Critérios de aceitação

- **Usabilidade:** 3 de 3 tarefas sem ajuda (100%)
- **Eficiência:** tarefa 2 em até 30 segundos e no máximo 3 toques
- **Satisfação:** nota igual ou superior a 4 na pergunta "Como você avalia a facilidade de usar estas telas?" (1 = muito difícil, 5 = muito fácil)

## Registro

Preencha um arquivo por rodada a partir de `modelo-registro-rodada.md`:

- `rodada-1.md`
- `rodada-2.md`
