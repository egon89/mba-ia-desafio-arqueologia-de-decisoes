# Decisões de arquitetura da Horalis

Porta de entrada das ADRs: a lista completa, a linha do tempo, o grafo de relações e o que foi avaliado e não virou ADR.

As ADRs de status Accepted descrevem decisões em vigor, algumas com emendas. As de status Superseded foram substituídas e ficam como histórico. Onde as fontes não dizem o porquê, quem decidiu ou o que aconteceu, o texto marca Needs Input em vez de completar a lacuna.

## Lista das ADRs

| ADR | Decisão | Data | Status | Relações |
|---|---|---|---|---|
| [ADR-001](ADR-001-postgresql-como-banco-de-dados.md) | PostgreSQL como banco de dados | 2019-04-01 | Accepted | relates to [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md) |
| [ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md) | Monólito Laravel com telas em Blade | 2019-04-02 | Accepted | nenhuma |
| [ADR-003](ADR-003-um-schema-por-clinica.md) | Um schema do PostgreSQL por clínica | 2019-04-02 | Superseded | superseded by [ADR-015](ADR-015-schema-unico-com-tenant-id.md)<br>depends on [ADR-001](ADR-001-postgresql-como-banco-de-dados.md) |
| [ADR-004](ADR-004-producao-em-uma-unica-vps.md) | Produção em uma única VPS | 2019-04-02 | Superseded | superseded by [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md) |
| [ADR-005](ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md) | Envio síncrono de lembretes por comando agendado | 2019-06-03 | Superseded | superseded by [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)<br>relates to [ADR-004](ADR-004-producao-em-uma-unica-vps.md) |
| [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md) | Fila no Redis com worker dedicado | 2020-02-12 | Accepted | supersedes [ADR-005](ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md)<br>relates to [ADR-003](ADR-003-um-schema-por-clinica.md)<br>relates to [ADR-004](ADR-004-producao-em-uma-unica-vps.md)<br>relates to [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md) |
| [ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md) | Interface única para canais de lembrete | 2020-03-10 | Accepted | amended by [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md)<br>depends on [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md) |
| [ADR-008](ADR-008-lembretes-por-sms-com-twilio.md) | Lembretes por SMS com Twilio | 2020-03-10 | Accepted | amended by [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md)<br>depends on [ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md) |
| [ADR-009](ADR-009-api-rest-com-versao-na-url.md) | API REST com versão na URL | 2021-02-17 | Accepted | relates to [ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md) |
| [ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md) | Tokens opacos do Sanctum para o app do paciente | 2021-02-17 | Accepted | amended by [ADR-015](ADR-015-schema-unico-com-tenant-id.md)<br>depends on [ADR-009](ADR-009-api-rest-com-versao-na-url.md)<br>relates to [ADR-003](ADR-003-um-schema-por-clinica.md) |
| [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md) | Migração da produção para a AWS | 2021-06-07 | Accepted | supersedes [ADR-004](ADR-004-producao-em-uma-unica-vps.md) |
| [ADR-012](ADR-012-anexos-em-bucket-privado-no-s3.md) | Anexos em bucket privado no S3 | 2021-08-10 | Accepted | depends on [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)<br>relates to [ADR-013](ADR-013-sessoes-do-painel-no-redis.md) |
| [ADR-013](ADR-013-sessoes-do-painel-no-redis.md) | Sessões do painel no Redis | 2021-08-10 | Accepted | depends on [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)<br>depends on [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md) |
| [ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md) | Criptografia de CPF e notas clínicas por campo, com hash para busca | 2022-05-04 | Accepted | nenhuma |
| [ADR-015](ADR-015-schema-unico-com-tenant-id.md) | Schema único com tenant_id | 2022-05-20 | Accepted | supersedes [ADR-003](ADR-003-um-schema-por-clinica.md)<br>amends [ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md)<br>depends on [ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md) |
| [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md) | WhatsApp como canal principal de lembretes, com SMS de reserva | 2023-09-12 | Accepted | amends [ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md)<br>amends [ADR-008](ADR-008-lembretes-por-sms-com-twilio.md) |

## Linha do tempo

A numeração segue a ordem das datas.

### 2019: o começo

- 04-01: PostgreSQL como banco ([ADR-001](ADR-001-postgresql-como-banco-de-dados.md)).
- 04-02: kickoff, com o monólito Laravel ([ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md)), um schema por clínica ([ADR-003](ADR-003-um-schema-por-clinica.md)) e a produção em uma VPS ([ADR-004](ADR-004-producao-em-uma-unica-vps.md)).
- 06-03: lembretes enviados na hora por um comando agendado ([ADR-005](ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md)).

### 2020: lembretes em fila e por SMS

- 02-12: fila no Redis com worker dedicado, que substitui o envio síncrono ([ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)).
- 03-10: interface única de canais ([ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md)) e SMS pelo Twilio ([ADR-008](ADR-008-lembretes-por-sms-com-twilio.md)).

### 2021: app do paciente e AWS

- 02-17: API com versão na URL ([ADR-009](ADR-009-api-rest-com-versao-na-url.md)) e tokens do Sanctum ([ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md)).
- 06-07: registro da migração da VPS para a AWS ([ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)).
- 08-10: com a segunda instância, anexos vão para o S3 ([ADR-012](ADR-012-anexos-em-bucket-privado-no-s3.md)) e sessões para o Redis ([ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).

### 2022: isolamento e proteção dos dados

- 05-04: criptografia de CPF e notas clínicas, condição posta antes de unificar os dados ([ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md)).
- 05-20: schema único com `tenant_id`, que substitui o schema por clínica ([ADR-015](ADR-015-schema-unico-com-tenant-id.md)).

### 2023: WhatsApp

- 09-12: WhatsApp como canal principal, com SMS de reserva ([ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md)).

## Relações entre as ADRs

A seta vai de quem declara a relação para a ADR citada. Cada relação inversa (superseded by, amended by) está representada pela seta direta. Linha contínua é substituição ou emenda, tracejada é dependência e sem ponta é `relates to`.

```mermaid
flowchart LR
    ADR001["001 PostgreSQL"]
    ADR002["002 Monólito Laravel"]
    ADR003["003 Schema por clínica"]
    ADR004["004 VPS única"]
    ADR005["005 Envio síncrono"]
    ADR006["006 Fila no Redis"]
    ADR007["007 Interface de canais"]
    ADR008["008 SMS com Twilio"]
    ADR009["009 API versionada"]
    ADR010["010 Tokens Sanctum"]
    ADR011["011 AWS"]
    ADR012["012 Anexos no S3"]
    ADR013["013 Sessões no Redis"]
    ADR014["014 Criptografia por campo"]
    ADR015["015 Schema único"]
    ADR016["016 WhatsApp"]
    ADR006 -->|"supersedes"| ADR005
    ADR011 -->|"supersedes"| ADR004
    ADR015 -->|"supersedes"| ADR003
    ADR015 -->|"amends"| ADR010
    ADR016 -->|"amends"| ADR007
    ADR016 -->|"amends"| ADR008
    ADR003 -.->|"depends on"| ADR001
    ADR007 -.->|"depends on"| ADR006
    ADR008 -.->|"depends on"| ADR007
    ADR010 -.->|"depends on"| ADR009
    ADR012 -.->|"depends on"| ADR011
    ADR013 -.->|"depends on"| ADR006
    ADR013 -.->|"depends on"| ADR011
    ADR015 -.->|"depends on"| ADR014
    ADR001 ---|"relates to"| ADR011
    ADR005 ---|"relates to"| ADR004
    ADR006 ---|"relates to"| ADR003
    ADR006 ---|"relates to"| ADR004
    ADR006 ---|"relates to"| ADR011
    ADR009 ---|"relates to"| ADR002
    ADR010 ---|"relates to"| ADR003
    ADR012 ---|"relates to"| ADR013
```

## Candidatos avaliados que não viraram ADR

O critério é a regra dos 3 Es. Uma decisão vira ADR quando é:

- **Estrutural:** muda componentes, fronteiras, dados ou integrações, e custa caro desfazer.
- **Evidente:** as fontes mostram que alguém escolheu um caminho. Falta de motivo ou de alternativa não reprova, vira Needs Input.
- **Estável:** vigorou de fato. Teste revertido e plano não implementado não contam.

| Candidato | Evidência | Por que ficou de fora |
|---|---|---|
| Busca de pacientes com Scout e Meilisearch | `a08461f`, `0494bd3`, `8629f57`; reverts `c99efbb`, `307e564`, `a9de541`; `contexto/slack/geral.md`, 2023-05-09 a 2023-06-07 | **Não é estável.** Era um teste de duas semanas, e o resultado foi "não compensou": o código foi revertido e o contêiner, desligado. |
| App consumindo GraphQL e agenda em um microsserviço | `docs/ARQUITETURA.md`, seção "Próximos passos" (`fd9a487`) | **Não é estável.** Eram planos de 2019 que o código nunca implementou. A API que existe é a da ADR-009. |
| Troca do php-cs-fixer pelo Pint | `d179407`, `97ab0bf`; `contexto/slack/geral.md`, 2023-01-10 | **Não é estrutural.** Muda o formatador do código, não o sistema. |
| Upgrades de Laravel e PHP | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9` | **Não é estrutural.** São versões novas da mesma plataforma, escolhida na ADR-002. |
| Upgrades de PostgreSQL e Redis no compose | `ea99585`, `3962b4f`, `c83bd4a` | **Não é estrutural.** O banco e o Redis continuam os mesmos, em versões novas. |
| Timeout, tentativas e backoff do job de lembrete | `83763e2`; `contexto/slack/arquitetura.md`, 2024-03-12 | **Não é estrutural.** É ajuste de parâmetros dentro da fila da ADR-006, depois de jobs presos e SMS repetidos. |
| Correção do fuso dos lembretes | `81c9949`; `contexto/slack/geral.md`, 2022-11-08 | **Não é estrutural.** É a correção de um defeito: os lembretes saíam 3h adiantados. |
| Evento de mudança de status e seus listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | **Não é estrutural.** Organiza o código dentro do monólito, sem componente nem integração nova, e desfazer é barato. |
| Serviço de disponibilidade da agenda | `e3b2252`, `8cd4f7d` | **Não é estrutural.** É uma refatoração que junta a regra de horários em uma classe. |
| Remoção do código de e-mail dos lembretes | `5b4aca3` | **Não é estrutural.** Apaga uma classe que já não era usada. A mudança de canal está nas ADRs 008 e 016. |
| Scheduler em contêiner próprio | `d93c79b` | **Não é estrutural.** Acrescenta um container ao `docker-compose.yml` para um comando que já existia, e custa pouco desfazer: são 11 linhas. |
| Sentry para erros | `2bc64ae` | **Não é estrutural.** Acrescenta uma integração de monitoramento, mas custa pouco desfazer: um pacote, um arquivo de configuração e uma chamada no tratamento de erros. |
| Cabeçalho `X-Clinica` na API e sua remoção | `e75f608`, `9356b12` | **Não é estrutural sozinho.** É um detalhe de como a API identifica a clínica, contado nas ADRs 010 e 015. |
| Regras de deploy: sexta-feira, 20h e congelamento de fim de ano | `contexto/slack/arquitetura.md`, 2020-02-14; `docs/postmortems/2022-04-12-deploy-travado.md`; `contexto/slack/geral.md`, 2024-12-13 | **Não é estrutural.** São regras de processo da equipe. |
| Sessão do painel em arquivo, em 2019 | `c5c258b` | **Não é evidente.** É o padrão que veio com o Laravel, sem sinal de escolha. A troca para o Redis está na ADR-013. |
| Ambiente de desenvolvimento: entrypoint, mailhog, tags fixas e s3mock | `eff7ee9`, `9ca4b39`, `989d7cc`, `23ac85a` | **Não é estrutural.** Mexe só no ambiente local. |
| Anexos em disco local, em 2019 | `33e9bfb` | **Não é estrutural sozinho**, e é o caso mais discutível da lista. Guardar no próprio servidor acompanha a VPS única (ADR-004); a mudança que pesa, para o S3, está na ADR-012. |
