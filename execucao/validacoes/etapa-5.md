# Validação da etapa 5: HLD (2026-12-22)

`validador-fatos`, cerca de 170 afirmações. Nenhum mecanismo extinto como atual, container ausente ou link errado. Achados conferidos no código e nos rastros, todos aceitos.

| Achado | Gravidade | Correção |
|---|---|---|
| Fluxo do lembrete terminava em `failed_jobs`, mas o agendamento é reenfileirado depois de 1 h | omissão grave | fluxo e risco de repetição |
| Sentry "sem dados pessoais" afirmava mais que `send_default_pii=false` | erro | logs e mensagens de erro podem levar dados |
| "Fora login e health, exigem usuário e clínica": logout e rotas de pacotes não | erro | escopo corrigido |
| Limite por IP, health, `tenants:criar`, volume do compose | imprecisão | corrigidos |
| Trava do `withoutOverlapping`; rastros de bucket, disco do banco e staging; índices e migrations na subida | omissão | acrescentados |

Comportamentos do Laravel e do Sentry não foram executados: não há `vendor/` no fork.
