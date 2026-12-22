# Catálogo de decisões

**Estado:** aprovado pelo usuário em 2026-12-22. Mudança a partir daqui passa por ele.
Detalhes, citações e linhas estão nos dossiês A, B e C. Slack = `contexto/slack/arquitetura.md`, salvo indicação.

## 1. Linha do tempo

| ADR | Arquivo | Data | Status | Dossiê |
|---|---|---|---|---|
| 001 | `ADR-001-postgresql-como-banco-de-dados.md` | 2019-04-01 | Accepted | A2 |
| 002 | `ADR-002-monolito-laravel-com-telas-em-blade.md` | 2019-04-02 | Accepted | A1 |
| 003 | `ADR-003-um-schema-por-clinica.md` | 2019-04-02 | Superseded | A3 |
| 004 | `ADR-004-producao-em-uma-unica-vps.md` | 2019-04-02 | Superseded | C 2.1 |
| 005 | `ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md` | 2019-06-03 | Superseded | B 2 |
| 006 | `ADR-006-fila-no-redis-com-worker-dedicado.md` | 2020-02-12 | Accepted | B 3 |
| 007 | `ADR-007-interface-unica-para-canais-de-lembrete.md` | 2020-03-10 | Accepted | B 4 |
| 008 | `ADR-008-lembretes-por-sms-com-twilio.md` | 2020-03-10 | Accepted | B 5 |
| 009 | `ADR-009-api-rest-com-versao-na-url.md` | 2021-02-17 | Accepted | C 2.2 |
| 010 | `ADR-010-tokens-opacos-do-sanctum-para-o-app.md` | 2021-02-17 | Accepted | C 2.3 |
| 011 | `ADR-011-migracao-da-producao-para-a-aws.md` | 2021-06-07 | Accepted | C 2.5 |
| 012 | `ADR-012-anexos-em-bucket-privado-no-s3.md` | 2021-08-10 | Accepted | C 2.6 |
| 013 | `ADR-013-sessoes-do-painel-no-redis.md` | 2021-08-10 | Accepted | C 2.7 |
| 014 | `ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md` | 2022-05-04 | Accepted | A4 |
| 015 | `ADR-015-schema-unico-com-tenant-id.md` | 2022-05-20 | Accepted | A5 |
| 016 | `ADR-016-whatsapp-como-canal-principal-de-lembretes.md` | 2023-09-12 | Accepted | B 6 |

## 2. Decisões

| ADR | Commits principais | Fonte da data | Motivo nas fontes | Alternativas rejeitadas |
|---|---|---|---|---|
| 001 | `c5c258b` | commit `c5c258b`, 2019-04-01; a ata de 02/04 confirma | **nenhum** | **nenhuma** |
| 002 | `c5c258b`, `92b00f0`, `5a498bb` | ata 2019-04-02 | time domina Laravel; três meses de prazo; telas simples | Node com SPA em React |
| 003 | `3b304c1`, `7a4da6a`, `797ec44`, `47031f4` | ata 2019-04-02 | orientação do advogado de isolar o máximo viável | banco único com `clinica_id` |
| 004 | `48fa4b5`, `ec48c0a` | ata 2019-04-02 | **nenhum** | **nenhuma** |
| 005 | `2187466`, `48fa4b5` | Slack 2019-06-03 | só a escala: "são 3 clínicas" | **nenhuma** |
| 006 | `e4cf1d5`, `2fb26b9`, `d79772d`, `6252025`, `8142e75` | Slack 2020-02-12 | lembretes duplicados e comando de 14 minutos | só `withoutOverlapping`; driver database; SQS |
| 007 | `850b301` | Slack 2020-03-10 | preparar para o WhatsApp | job chamar o Twilio direto; canal por clínica (adiado) |
| 008 | `8aad430`, `ecca671`, `13eb367` | Slack 2020-03-10 | paciente não lê e-mail; faltas em 22% | melhorar o e-mail; WhatsApp em 2020 |
| 009 | `e75f608`, `c1f87bc`, `5d1b376`, `b267361` | Slack 2021-02-17 | app de loja não se atualiza à força; visível no log | versão no header |
| 010 | `4381c6b`, `e75f608` | Slack 2021-02-17 | revogar é apagar a linha; pacote oficial | JWT com blacklist ou refresh |
| 011 | `69b2887`, `cad4e26` | Slack 2021-06-07 | **nenhum** | **nenhuma** |
| 012 | `72295a3`, `1eec607`, `220dd2e` | Slack 2021-08-10 | download falhava com duas instâncias | **nenhuma** |
| 013 | `4e96d46` | Slack 2021-08-10 | sessão se perdia ao trocar de instância | **nenhuma** |
| 014 | `1be1d22`, `98ff77d`, `1896d92`, `0b019de` | e-mail 2022-05-04 | orientação da DPO para poder unificar os dados | só criptografia em repouso; criptografar junto ou depois |
| 015 | `396964c`, `e75b0d0`, `08fab1a`, `f60eb60`, `827b1b7`, `9356b12` | ata 2022-05-20 | migration crescia com o número de clínicas; estado misto no deploy | migrations em paralelo; banco por clínica; RLS |
| 016 | `174d1ba`, `e1dc55f`, `16d93d2`, `0e38e8f` | `contexto/slack/geral.md` 2023-09-12 | faltas de 18% para 11% no piloto | só SMS; BSP |

## 3. Relações

| De | Relação | Para | Sustentação |
|---|---|---|---|
| 015 | supersedes | 003 | ata 2022-05-20; `827b1b7` |
| 011 | supersedes | 004 | Slack 2021-06-07 |
| 006 | supersedes | 005 | Slack 2020-02-12; `d79772d` |
| 016 | amends | 008 | SMS passa de canal único a reserva; geral 2023-09-12 |
| 016 | amends | 007 | "um canal pra todo mundo, configurado no .env" (Slack 2020-03-10 10:27) vira cadeia de canais, e o contrato ganha `aceita()`; `16d93d2` |
| 015 | amends | 010 | clínica na API deixa de vir do `X-Clinica` e passa a vir do token; Slack 2021-02-18; ata 2022-05-20; `08fab1a`, `f60eb60`, `9356b12`. A Decisão da 010 precisa registrar tokens no schema da clínica e `X-Clinica` |
| 015 | depends on | 014 | ata: "só começa depois" da criptografia |
| 003 | depends on | 001 | `7a4da6a` troca o `search_path` |
| 005 | relates to | 004 | usava o cron e o SMTP da VPS; nenhuma fonte condiciona uma à outra |
| 007 | depends on | 006 | quem chama a interface é o job; Slack 2020-03-10 |
| 008 | depends on | 007 | "o SMS é outra implementação" |
| 010 | depends on | 009 | autentica essa API; mesmo fechamento em 2021-02-17 |
| 012 | depends on | 011 | S3 é serviço da AWS; role da aplicação só com put/get no bucket (Slack 2021-08-10 11:08); **inferida** |
| 013 | depends on | 006 | Redis que "a gente já tem" |
| 013 | depends on | 011 | "que a gente já tem no ElastiCache" |
| 009 | relates to | 002 | "a api mora no mesmo monolito" |
| 006 | relates to | 003 | dúvida sobre o schema da tabela de jobs |
| 006 | relates to | 004 | Redis sobe na VPS; Postgres apertado |
| 010 | relates to | 003 | tabela de tokens no schema da clínica |
| 012 | relates to | 013 | mesma causa, a segunda instância |
| 001 | relates to | 011 | banco passa ao RDS |
| 006 | relates to | 011 | Redis passa ao ElastiCache; a revisão do SQS prometida em 2020 não aparece |

## 4. Needs Input obrigatórios

| ADR | O que as fontes não respondem |
|---|---|
| 001 | motivo e alternativas |
| 002 | se a escolha foi discutida antes do commit de 01/04; se a revisão prevista para quando houvesse app ocorreu; por que o microsserviço de agenda de 2020 não saiu |
| 003 | por que não um banco por clínica já em 2019 |
| 004 | motivo, alternativas e provedor |
| 005 | alternativas; por que 10 minutos e 24 horas |
| 006 | se o SQS foi revisto na ida para a AWS; arranjo do worker na VPS |
| 007 | consequências negativas; por que nunca houve canal por clínica |
| 008 | outros provedores avaliados; como o SMS ficou só em 3 clínicas com configuração global; por que o código de e-mail foi apagado |
| 009 | por que REST e não o GraphQL planejado em 2019; até quando a v1 fica viva |
| 010 | se e como tokens são revogados; se não expirar foi escolha |
| 011 | motivo, alternativas, quem decidiu e quando |
| 012 | alternativas; por que 10 minutos de validade |
| 013 | alternativas; por que o cache mudou junto |
| 014 | se a conversão terminou em todos os schemas; como a recepção buscava por CPF antes; onde ficam as chaves em produção e se há rotação; se o RIPD foi atualizado e o acesso ao banco, restringido |
| 015 | por que o `tenant_id` saiu do job; o que rodava entre 25/06 e 28/06; como nascem clínicas desde então |
| 016 | quem decidiu e quando começou o piloto; como o aceite foi colhido; consequências negativas |

## 5. Divergências a registrar

| ADR | Divergência | Fonte adotada |
|---|---|---|
| **015** | **motivo:** a ata diz deploy e nega economia; Helena, em 2023-10-17, diz "pra economizar no RDS" | ata: é do dia, feita por quem decidiu, e nega o custo expressamente |
| 015 | a ata previa `tenant_id` no payload do job; `827b1b7` o retirou | código, para o que vigora |
| 003 | a ata atribui ao advogado o princípio; `docs/ARQUITETURA.md`, o próprio mecanismo | ata: é do dia e mais precisa |
| 002 | a ata é de 02/04; o repositório já trazia Laravel em 01/04 | ata, para a decisão |
| 004 | backups: Rafael (ata e Slack) ou provedor (`docs/ARQUITETURA.md`) | sem escolha; registrar |
| 005 | autoria: Juliana se diz autora; o commit é do Rafael | sem escolha; registrar |
| 006 | jobs de 2022 "no Redis", mas reenviados de `failed_jobs`; supervisor no contêiner ou no host | registrar as duas |
| 009 | o plano de 2019 era GraphQL; a decisão de 2021 é REST, sem citar o plano | Slack 2021-02-17 e código |
| 012 | `72295a3` é de 10:40; a decisão no Slack, de 11:05 do mesmo dia | registrar; a data não muda |
| 010 | "um token por dispositivo" virou nome opcional | código |
| 013 | "é só SESSION_DRIVER=redis"; o commit muda também o cache | código |
| 014 | a busca por CPF "precisa continuar funcionando", mas nasce em `98ff77d` | git, para o repositório |
| 014 | a ata diz "em produção desde 17/05"; o git prova commits de 10 e 12/05, não o deploy | registrar as duas |
| 016 | o piloto é de julho e agosto; o código começa em `174d1ba`, em setembro; o anúncio é das 10:00 e `16d93d2`, das 16:00 | registrar as duas |

## 6. O que cada ADR não pode afirmar

- **001:** que o Postgres foi escolhido por causa dos schemas, nem que MySQL foi avaliado.
- **008:** que o SMS chegou a todas as clínicas em 2020.
- **010:** que houve vazamento pelo `X-Clinica`, nem que revogação existe no código.
- **011:** que disco, SMTP ou Postgres motivaram a mudança, nem que custo foi o motivo. O log e o proxy de `69b2887` não citam AWS.
- **012 e 013:** alternativas como disco compartilhado ou afinidade de sessão.
- **014:** que a busca por CPF foi "preservada".
- **015:** que a perda do teste causou o bug de fuso. O "sim" do Thiago só confirma que a conta caiu.
- **016:** que os 11% valem para todas as clínicas.

## 7. Descartados propostos para o índice

| Candidato | Evidência | E que falha |
|---|---|---|
| Busca com Scout e Meilisearch | `a08461f`, `0494bd3`, `8629f57`; reverts `a9de541`, `307e564`, `c99efbb` | estável |
| GraphQL e microsserviço de agenda | `docs/ARQUITETURA.md`, `fd9a487` | estável |
| php-cs-fixer trocado pelo Pint | `d179407`, `97ab0bf` | estrutural |
| Upgrades de Laravel e PHP | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9` | estrutural |
| Upgrades de PostgreSQL e Redis | `ea99585`, `3962b4f`, `c83bd4a` | estrutural |
| Timeout, tentativas e backoff | `83763e2` | estrutural |
| Hotfix do fuso dos lembretes | `81c9949` | estrutural |
| Evento de status e listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | estrutural |
| Serviço de disponibilidade | `e3b2252`, `8cd4f7d` | estrutural |
| Remoção do código de e-mail | `5b4aca3` | estrutural |
| Scheduler em contêiner próprio | `d93c79b` | estrutural |
| Sentry | `2bc64ae` | estrutural |
| `X-Clinica` e sua remoção | `e75f608`, `9356b12` | estrutural; contado nas ADRs 010 e 015 |
| Regras de deploy (sexta, 20h, congelamento) | Slack 2020-02-14; `docs/postmortems/2022-04-12-deploy-travado.md`; geral 2024-12-13 | estrutural: processo |
| Sessão em arquivo (2019) | `c5c258b`, `docs/ARQUITETURA.md` | evidente: é o padrão do Laravel; contada na ADR-013 |
| Ambiente de desenvolvimento (entrypoint, mailhog, tags fixas, s3mock) | `eff7ee9`, `9ca4b39`, `989d7cc`, `23ac85a` | estrutural |
| Anexos em disco local | `33e9bfb` | estrutural, discutível: cabe na hospedagem em VPS única (004); contado na ADR-012 |

## 8. Decisões do portão (usuário, 2026-12-22)

1. **Anexos em disco local (2019):** só entra se o conjunto não passar de 16. Hoje são 16, então fica **fora**, contado no contexto da ADR-012. Se alguma ADR sair, ele é o primeiro da fila.
2. **015 amends 010:** aprovado.
3. **Data da 011:** 2021-06-07, dita na ADR como data do registro, não da escolha.
4. **PostgreSQL é a ADR-001, com data de 2019-04-01**, e o monólito é a ADR-002, com 2019-04-02. A ordem dos dossiês e das hipóteses do PLANO é a antiga.
5. **016 amends 007:** aprovado. Substitui o `depends on` que havia entre as duas, para manter uma relação por par.
6. **Catálogo aprovado.**
