# Validação da etapa 3.1: ADR-015 (2026-12-22)

Agente `validador-fatos`, cerca de 75 afirmações. Nenhum hash, data, autor, caminho ou citação foi refutado. Os 11 achados foram conferidos na fonte pelo orquestrador, aceitos e aplicados.

| # | Achado | Correção |
|---|---|---|
| 1 | "uma coluna por clínica" escondia que a opção de 2019 era quase a adotada em 2022 | "banco único com a coluna `clinica_id`" |
| 2 | aviso do código tratado como fato ocorrido (pacientes entrarem de novo) | dito como aviso, sem registro do que houve |
| 3 | a condição da ADR-014 parecia cumprida | conversão pendente na ata; Needs Input |
| 4 | mudança na ADR-010 pela metade | slug no login e tabela de tokens |
| 5 | faltava dizer que Helena acompanhou a consulta à DPO | acrescentado |
| 6 | `tenant_id` nulo e escopo sem contexto fora da tabela | duas linhas |
| 7 | testes incompletos | `e5cb391` e ausência de teste de job com duas clínicas |
| 8 | queda da conta sem ressalva | ressalva |
| 9 | revisão obrigatória sem situação | dito que não há registro |
| 10 | Needs Input só no corpo | levado à seção |
| 11 | evidências faltando | `2fb26b9` e pasta das migrations |

Não verificável: o que rodou em produção e as relações com ADRs ainda não escritas.
