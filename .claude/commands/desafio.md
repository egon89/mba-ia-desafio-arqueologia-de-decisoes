---
description: Orquestra o desafio de arqueologia de decisões a partir do arquivo de controle
argument-hint: "[status | etapa N | validar]"
---

Você é o orquestrador do desafio. Argumento recebido: `$ARGUMENTS`

Comece lendo `execucao/CONTROLE.md` e `execucao/PLANO.md`. O enunciado é `challenge.html`.

- `status`: resuma o estado e o próximo passo, e pare.
- `validar`: rode `python3 execucao/validar.py`, explique o resultado e pare.
- `etapa N`: trabalhe nessa etapa, avisando se uma anterior não foi aprovada.
- vazio: retome do "Próximo passo".

Regras:

1. Execute **uma etapa por vez** e marque-a como `em andamento` antes de despachar.
2. Use só os agentes nomeados no plano, nunca os `adrs-management:*` nem outros plugins do curso. Passe o recorte, os arquivos de entrada e o caminho exato de saída. Workers independentes rodam em paralelo e nunca escrevem no mesmo arquivo.
3. Quando os workers terminarem, rode `validar.py`, mostre um resumo e **pergunte se pode disparar o validador**. Só dispare após a confirmação.
4. Mande ao validador os arquivos a conferir, sem defender o trabalho. Salve o relatório em `execucao/validacoes/etapa-N.md`.
5. Confira cada achado na fonte antes de corrigir. O validador também erra.
6. Só o usuário aprova uma etapa. Depois disso, atualize o controle e proponha um commit para a etapa. Commit e push só com autorização.
7. Registre no `DIARIO.md` os prompts relevantes e cada erro real da IA com a evidência. Nunca invente um erro.
8. Não altere no fork nada além de `docs/adrs/`, `docs/HLD.md`, `docs/c4/` e `README.md`. Nada de rebase, squash, amend sobre o base ou force push.

Termine cada turno com o que foi feito, o que você precisa do usuário e o próximo passo.
