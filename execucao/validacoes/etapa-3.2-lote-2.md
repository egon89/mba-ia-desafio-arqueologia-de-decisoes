# Validação da etapa 3.2, lote 2: ADRs 006 a 010 (2026-12-22)

Dois `validador-fatos`, cerca de 210 afirmações. Nenhum hash, caminho, data ou citação reprovado e nenhum motivo inventado. Achados conferidos na fonte pelo orquestrador, todos aceitos.

| ADR | Achado | Gravidade | Correção |
|---|---|---|---|
| 009 | faltava a troca de campos da resposta na v1 (`5da94bb`), que o dossiê C citou sem notar a remoção | alta, omissão | acrescentada, sem chamar de quebra |
| 009 | incidente de 2022 sugerido como efeito da decisão | média | causa atribuída pelo postmortem |
| 009 | fala de Rafael no fator errado; critério da v2 | baixa | corrigido; citado o rascunho no Postman |
| 007 | dois efeitos negativos visíveis no `850b301` fora da ADR | média, omissão | acrescentados como efeito no código |
| 007 | citação de Rafael parecia ser de Helena; saída do e-mail no commit errado | média | corrigido |
| 008 | expansão do SMS com duas versões no mesmo texto; código de e-mail já sem uso | média | corrigido |
| 006 | "propôs" em vez de decidiu, em 11/02; contra do worker atribuído ao Redis; `queue:restart` no deploy | baixa | corrigido |
| 005 | mesma questão de 11/02, em ADR já aprovada | baixa | corrigido |
| 010 | dúvida de 18/02 sem data no contexto; data do escopo | baixa | corrigido |
