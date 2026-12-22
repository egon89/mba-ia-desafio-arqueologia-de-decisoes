# Validação da etapa 6: C4 (2026-12-22)

`validador-fatos`, 44 elementos e 58 relações. Versões e portas conferem; nenhum container ausente nem mecanismo extinto. Achados conferidos no código, todos aceitos.

| Achado | Gravidade | Correção |
|---|---|---|
| Sessão e limite atribuídos aos controllers | erro | componente "Middlewares web e api", também incluído na tabela do HLD com o Handler |
| Comando de cifragem sem a seta direta ao banco | erro | acrescentada |
| Faltavam identificar→models e painel→tenancy | erro | acrescentadas |
| Job e enfileirador pareciam ir ao banco sem models | erro | rótulo "pelos models" |
| s3 dentro da fronteira no C2 e fora no C1 | imprecisão | fora nos dois |
| "Antecede" para todas as rotas; sentido da fila; descrições incompletas | imprecisão | corrigidos |
