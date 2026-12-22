# Dossiê C: API do paciente e infraestrutura

Recorte: API v1, Sanctum, identificação da clínica na API, VPS, AWS, balanceador, S3, sessões, scheduler, health check, Sentry, logs, compose, planos de 2019.

Fontes lidas inteiras: `contexto/LEIA-ME.md`, `contexto/slack/arquitetura.md`, `contexto/slack/geral.md`, `contexto/atas/2019-04-02-kickoff-tecnico.md`, `contexto/atas/2022-05-20-reuniao-tenancy.md`, `contexto/emails/2022-05-03-dpo-criptografia.md`, `docs/ARQUITETURA.md`, `docs/postmortems/2022-04-12-deploy-travado.md`. Histórico completo (`git log --all`) percorrido, com `git show` nos commits citados.

Convenções:
- **SA:n** = linha n de `contexto/slack/arquitetura.md`; **SG:n** = linha n de `contexto/slack/geral.md`.
- Código sem hash = HEAD (`683762f`).
- Horários de commit em -0300. Nenhum commit deste recorte tem corpo na mensagem: só a linha de assunto. O git nunca dá o motivo.

---

## 1. Respostas diretas às perguntas

| Pergunta | Resposta | Evidência |
|---|---|---|
| Alguma fonte diz por que a Horalis saiu da VPS? | **Não.** Há problemas da VPS registrados em 2020, mas nenhuma fonte os liga à migração. | SA:16, SA:25, SA:68 (problemas); SA:105 (anúncio sem motivo) |
| Por que AWS e quais alternativas? | **Não há resposta.** Nenhum outro provedor é citado em fonte alguma. | busca nos rastros e no histórico |
| Primeira evidência da migração? | Commit `69b2887`, 2021-05-11, que prepara a aplicação para um load balancer. Não cita AWS. A primeira fonte que **nomeia** a migração é SA:105, 2021-06-07, já concluída. | `69b2887`; SA:105 |
| Última evidência? | No git, `cad4e26` (2021-06-08), que remove os scripts da VPS. Nos rastros, o desligamento da VPS estava **previsto** para o dia 30 (SA:105); nenhuma fonte confirma que ocorreu. | `cad4e26`; SA:105 |
| Alguma fonte diz por que a VPS em 2019? | **Não.** A ata só registra a escolha, sem motivo nem alternativa, embora registre ambos para a stack e para o isolamento. | ata de 2019, linha 48 |
| S3 e sessões no Redis são uma decisão ou duas? | **Duas**, com a mesma causa e no mesmo dia. Ver seção 2.7. | SA:121, SA:122 |
| Alternativas registradas para cada uma? | **Nenhuma, para nenhuma das duas.** A retirada da segunda instância (SA:119) foi contenção temporária, "por enquanto", e não opção de desenho. | SA:119 a SA:126 |
| O `CACHE_DRIVER` mudou junto? Alguém explica? | **Mudou**, no mesmo commit `4e96d46`. **Ninguém explica.** O Slack diz o contrário: "sessão é só SESSION_DRIVER=redis". | `4e96d46`; SA:126 |
| S3 local trocado: commit e motivo? | `23ac85a`, 2025-07-08, minio para s3mock. Mensagem: "bucket criado na subida do s3 local". **Ela não menciona a troca de ferramenta** e nenhum rastro a comenta. | `23ac85a` |
| "Um token por dispositivo" foi implementado? | **Só como rótulo.** O campo `dispositivo` é opcional e vira o nome do token; nada impede vários tokens no mesmo aparelho. | `app/Http/Controllers/Api/V1/AuthController.php:21` e `:36` |
| O que saiu diferente do Slack? | Ver a tabela da seção 5. | |

### Situação das hipóteses do PLANO

| # | Hipótese | Resultado |
|---|---|---|
| 4 | VPS única, 2019-04-02 | **Confirmada**, com Needs Input de motivo e de alternativas |
| 9 | REST com versão na URL, 2021-02-17 | **Confirmada**. Rejeitada: versão no header |
| 10 | Sanctum com token opaco, 2021-02-17 | **Confirmada**. Rejeitado: JWT. Ressalva: `X-Clinica` foi combinado em **2021-02-18**, um dia depois, e saiu em `9356b12` |
| 11 | AWS, 2021-06-07 | **Confirmada com ressalva**: a data é a do registro, não a da escolha. Só se sabe que a escolha é anterior |
| 12 | S3 com URL temporária, 2021-08-10 | **Confirmada** |
| 13 | Sessões no Redis, 2021-08-10 | **Confirmada**. O commit inclui também o cache, o que a hipótese não dizia |

---

## 2. Decisões

### 2.1 Hospedagem em uma VPS única (hipótese 4)

- **Enunciado:** hospedar toda a produção da Horalis em uma única VPS administrada pelo Rafael.
- **Primeira menção:** ata de 2019-04-02, linha 48.
- **Data proposta:** 2019-04-02, data da ata.
- **Decisores que a fonte sustenta:** participantes da ata: Helena Duarte, Rafael Lima, Juliana Prado. A contratação foi do Rafael.

**O que mudou (git):**

| Commit | Data | Autor | Arquivos |
|---|---|---|---|
| `fd9a487` | 2019-06-14 | Rafael Lima | `docs/ARQUITETURA.md` |
| `48fa4b5` | 2019-06-25 | Rafael Lima | `scripts/deploy.sh`, `scripts/crontab` |
| `ec48c0a` | 2019-07-24 | Rafael Lima | `README.md` (seção Deploy, por SSH) |
| `e4cf1d5` | 2020-02-12 | Marcos Teixeira | `scripts/supervisor/horalis-worker.conf`, `scripts/deploy.sh`, `docker-compose.yml` |

**Por que mudou (rastro):** não há motivo. A ata diz só:
> "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups." (ata de 2019, linha 48)

A configuração resultante está em `docs/ARQUITETURA.md`:
> "Produção roda numa única VPS: nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor, com backup diário do banco feito pelo provedor."

**Alternativas:** nenhuma registrada.

**Consequências observadas:**
- Deploy por um script único via SSH, com `php artisan down` antes e `up` depois (`48fa4b5`).
- Banco sob pressão: "Postgres, que já fica apertado na VPS de tarde" (Rafael, SA:25).
- E-mail lento: "o smtp da VPS fica lento de tarde" (Juliana, SA:16). O SMTP era "do provedor da VPS" (ata de 2019, linha 49), portanto a lentidão não prova falta de recursos na máquina.
- Disco: "o disco da VPS tá em 85%, quem cuida dos backups?" (SA:68, 2020-05-06). Caiu para 52% após limpeza (SA:71).
- Condicionou a fila de 2020: o SQS caiu porque "a gente nem tá na aws" (SA:27) e "não vou abrir conta na aws só pra ter fila" (SA:28).
- Anexos e sessões ficavam no disco do servidor (`docs/ARQUITETURA.md`, seções Anexos e Autenticação).

**Situação no HEAD:** não existe mais. `scripts/` foi removido por inteiro em `cad4e26`. Status sugerido: Superseded pela migração para a AWS.

**Relações:** superseded by AWS (SA:105: "migração da VPS pra AWS").

**Needs Input:**
- Por que VPS, e não outra forma de hospedagem? Outras foram avaliadas?
- Qual provedor e qual tamanho de máquina?

**Divergências:**
- **Backups:** a ata diz que o Rafael cuida deles; `docs/ARQUITETURA.md` diz que são feitos "pelo provedor". Em 2020 o Rafael responde "eu. tem dump velho lá, limpo hoje" (SA:69). O Slack favorece a ata, mas os dois arranjos podem ter coexistido.
- **Worker:** SA:42 fala em container `worker` "com supervisor"; o arquivo versionado para a VPS roda `php /var/www/horalis/artisan` direto no host (`e4cf1d5`). É assunto do dossiê B.

---

### 2.2 API REST no monólito, com a versão na URL (hipótese 9)

- **Enunciado:** expor ao app do paciente uma API REST dentro do mesmo monólito, com a versão no caminho (/api/v1).
- **Primeira menção:** SA:80 a SA:83, 2021-02-17.
- **Data proposta:** 2021-02-17, fechamento em SA:93: "fechado: REST, /api/v1, Sanctum com um token por dispositivo".
- **Decisores:** Beatriz Nogueira (proposta), Rafael Lima (aprovação). Marcos Teixeira questionou.
- **Contexto de 2019:** o app estava fora do MVP (ata de 2019, linha 30). Ao descartar Node com SPA em React, a ata registra que o Rafael "comentou que pode fazer sentido rever no futuro se houver app ou front mais rico, mas não agora" (linha 43). O app chegou em 2021, e a conversa daquele ano não menciona essa ressalva.

**O que mudou (git):**

| Commit | Data | Autor | Conteúdo |
|---|---|---|---|
| `e75f608` | 2021-03-04 | Beatriz Nogueira | cria o prefixo v1 em `routes/api.php` e a rota de login |
| `c1f87bc` | 2021-03-09 | Beatriz Nogueira | GET /horarios |
| `5d1b376` | 2021-03-11 | Beatriz Nogueira | GET e POST /agendamentos, `app/Http/Resources/AgendamentoResource.php` |
| `b267361` | 2021-03-17 | Beatriz Nogueira | DELETE /agendamentos/{id} |
| `4f09b9c` | 2021-03-23 | Beatriz Nogueira | `tests/Feature/Api/AgendamentosTest.php` |

Em produção em 2021-03-24 (SA:100). Evolução posterior, sempre dentro da v1:
- `7be0a67` (2021-04-06): 409 para horário ocupado
- `1cd87ff` (2021-07-13): paginação
- `5da94bb` (2021-10-05): profissional e serviço na resposta
- `bc6e413` (2022-04-11): convênio
- `09c6423` (2024-01-16): reagendamento, pelo campo `reagendar_de` do POST, sem rota nova
- `c982411` (2024-10-08): cancelar agendamento de outro paciente passa de 403 para 404

**Por que mudou (rastro):**
- Versionar: "app de loja não dá pra forçar atualização, tem paciente que vai ficar meses com a versão velha instalada" (Beatriz, SA:83) e "a gente não pode quebrar contrato. se mudar muito, vira /api/v2 e a v1 continua viva até o pessoal atualizar" (SA:84).
- Na URL: "na URL é mais fácil de enxergar no log e de rotear. e no app é só a base url" (SA:86). Rafael: "vai de URL. simples" (SA:87).
- No monólito: "tudo blade. a api mora no mesmo monolito, em routes/api.php" (SA:82). É afirmação, sem justificativa.

**Alternativas:**
- **Versão no header** (Marcos, SA:85: "versão no header não seria mais \"correto\"?"). Caiu por visibilidade no log, roteamento e simplicidade no app (SA:86).
- **GraphQL**: era o plano de 2019 em `docs/ARQUITETURA.md`, mas **não foi citado** na conversa de 2021. Não pode constar como alternativa avaliada em 2021.

**Consequências observadas:**
- A v2 nunca foi necessária: "o app 3.0 continua usando /api/v1, não precisou de v2" (Beatriz, SA:157, 2023-08-01).
- O upgrade para Laravel 10 não mudou o contrato: "nada, só dependência" (Rafael, SA:156).
- A API passou a sofrer os incidentes do monólito: no deploy de 12/04/2022 o app recebeu erro 500 em GET /api/v1/agendamentos (postmortem, seção Impacto).

**Situação no HEAD:** vigente. `routes/api.php:8` a `:17`, com cinco rotas. Prefixo /api em `app/Providers/RouteServiceProvider.php:33`.

**Relações:** relates to monólito Laravel com Blade (SA:82); relates to Sanctum (mesma thread e mesmo fechamento, SA:93).

**Needs Input:**
- Por que REST e não o GraphQL planejado em 2019? Ninguém registrou o abandono.
- A revisão prevista na ata de 2019 para quando houvesse app foi feita? SA:82 só afirma que a API fica no monólito.
- Existe política para encerrar uma versão antiga? As fontes só dizem que a v1 "continua viva".

---

### 2.3 Autenticação do app com Sanctum, token opaco no banco (hipótese 10)

- **Enunciado:** autenticar o paciente na API com tokens opacos do Laravel Sanctum, guardados no banco.
- **Primeira menção:** SA:88 a SA:93, 2021-02-17. **Data proposta:** 2021-02-17 (SA:93).
- **Decisores:** Rafael Lima (propôs o Sanctum), Beatriz Nogueira (aceitou), Juliana Prado (levantou a revogação).

**O que mudou (git):**

| Commit | Data | Autor | Conteúdo |
|---|---|---|---|
| `4381c6b` | 2021-03-02 | Beatriz Nogueira | `composer.json` (laravel/sanctum), `config/sanctum.php`, migration da tabela de tokens em `database/migrations/tenant/2019_12_14_000001_create_personal_access_tokens_table.php` |
| `e75f608` | 2021-03-04 | Beatriz Nogueira | `app/Http/Controllers/Api/V1/AuthController.php`, `app/Models/Paciente.php` com HasApiTokens, senha do paciente, `X-Clinica` no middleware |
| `7e10085` | 2021-04-20 | Juliana Prado | a recepção define a senha do app no cadastro do paciente |

**Por que mudou (rastro):**
- Revogação: "jwt stateless é chato de revogar. paciente perde o celular, clínica bloqueia o paciente, como derruba o token?" (Juliana, SA:89).
- "aí a gente reinventa sessão em cima de jwt. o Sanctum resolve: token opaco guardado no banco, revogar é apagar a linha" (Rafael, SA:91).
- "é oficial do laravel, menos uma dependência de terceiro" (Beatriz, SA:92).

**Alternativa:** JWT com tymon/jwt-auth (SA:88), com "blacklist no cache, ou token curto com refresh" para revogar (SA:90). Caiu pelos motivos acima.

**Consequências observadas:**
- Como a tabela de tokens ficava no schema da clínica, a API precisava saber a clínica **antes** de autenticar. Daí o `X-Clinica` (seção 2.4).
- Na unificação de 2022 os tokens não foram copiados: o comando de cópia avisa "Os tokens do app não são copiados: os pacientes vão precisar entrar de novo." (`f60eb60`, `app/Console/Commands/UnificarSchemas.php`). Nenhum rastro relata a reação dos pacientes.
- A tabela de tokens foi para `database/migrations/` em `08fab1a` (2022-06-09).

**Situação no HEAD:** vigente.
- Rotas protegidas por auth:sanctum e tenant: `routes/api.php:11`
- Emissão: `app/Http/Controllers/Api/V1/AuthController.php:36`
- Tokens sem prazo: `config/sanctum.php:52` (`'expiration' => null`). A coluna `expires_at` existe desde `40d1dc9`, mas o createToken não recebe validade.
- **Revogação não implementada.** Não há rota de logout nem código que apague tokens. `git grep` por `tokens()` e `currentAccessToken` em `app/`, `routes/` e `tests/` não retorna nada, e `git log -S'tokens()'` mostra que nunca houve. O principal motivo da escolha não virou funcionalidade no repositório.

**"Um token por dispositivo":** combinado em SA:93, implementado só em parte. O login aceita `dispositivo` opcional, usado como nome do token, com "app" como padrão. O login não apaga o token anterior do mesmo aparelho. O README de 2025 documentava o corpo do login sem `dispositivo` (`dafd64b`).

**Relações:** relates to API v1; relates to um schema por clínica (SA:94 e SA:95).

**Needs Input:**
- A revogação é feita à mão no banco? Alguém já precisou fazer?
- "Um token por dispositivo" significava unicidade ou só identificação?
- A ausência de expiração foi escolha ou padrão do pacote?

---

### 2.4 Identificação da clínica na API: corpo do login, `X-Clinica` e `9356b12`

**Sugestão:** não abrir ADR própria. É consequência do Sanctum com schema por clínica, corrigida pela unificação. Cabe como evolução nas ADRs do Sanctum e do `tenant_id`. A decisão final é do portão da etapa 2.

**Linha do tempo:**

1. **2021-02-18, combinado.** Beatriz: "a tabela personal_access_tokens fica em qual schema? o paciente loga antes de a gente saber a clínica" (SA:94). Rafael: "no schema da clínica. o app manda o slug da clínica no login e no header X-Clinica, e o middleware ajusta o search_path antes do sanctum" (SA:95).
2. **2021-03-04, `e75f608`.** Login recebe `clinica` no corpo. `app/Http/Middleware/DefinirSchemaTenant.php` usa o usuário logado ou, sem ele, o header.
3. **2021-03-09, `c1f87bc`.** As rotas declaram `tenant.schema` antes de `auth:sanctum`, na ordem combinada. É a ordem **declarada** em `routes/api.php`; a execução nessa ordem não está comprovada, e os testes de `4f09b9c` autenticam com `Sanctum::actingAs`, sem passar por um token real nas rotas protegidas.
4. **2022-05-20, ata.** A nova regra: "um middleware identifica a clínica do usuário logado (ou do token, na API)". O ajuste da API ficou com a Beatriz, prazo 2022-06-10.
5. **2022-06-28, `827b1b7`.** Rafael remove o schema por clínica, mas **mantém** o header, em `app/Http/Middleware/IdentificarTenantPorCabecalho.php`.
6. **2022-07-12, `9356b12` (Beatriz).** Apaga esse middleware e inverte a ordem declarada nas rotas: primeiro auth:sanctum, depois `tenant`, que lê a clínica do paciente dono do token. Os testes deixam de enviar o header.

**O que mudou:** entre `827b1b7` e `9356b12`, o middleware das rotas da API lia a clínica do header enviado pelo cliente. Desde `9356b12`, lê do cadastro do paciente autenticado.
**Por que mudou:** a ata de 2022 **prevê** o token como origem da clínica, mas não justifica esse ponto. A mensagem do commit é só "fix(api): tenant identificado pelo dono do token".
**O que ninguém respondeu:** por que foi classificado como `fix`; se houve falha ou uso indevido do header; por que o prazo de 2022-06-10 não foi cumprido. O commit saiu 14 dias depois de `827b1b7` (2022-06-28) e 17 dias depois da janela em produção, no sábado 2022-06-25 (SA:147). **Nenhuma fonte fala em vazamento ou incidente. Não afirmar isso na ADR.**

**HEAD:** `X-Clinica` não existe no código. O slug continua obrigatório no login (`app/Http/Controllers/Api/V1/AuthController.php:20`). Middleware atual: `app/Http/Middleware/IdentificarTenant.php:17` a `:25`. Quem ainda enviar o header é simplesmente ignorado.

---

### 2.5 Migração da VPS para a AWS (hipótese 11)

- **Enunciado:** mover a produção da VPS para a AWS, com banco e Redis gerenciados.
- **Primeira menção nominal:** SA:105, 2021-06-07.
- **Data proposta:** 2021-06-07, a primeira fonte que nomeia a migração. A ADR precisa dizer que é a data do **registro**, porque a escolha é anterior e não está documentada. O término foi "na sexta", isto é, 2021-06-04. Alternativa defensável: 2021-05-11 (`69b2887`), mas esse commit não cita AWS.
- **Decisores:** Needs Input. O Rafael anuncia; o Thiago entrou depois de a migração terminar (SA:103 e SA:105). Nenhuma fonte diz quem mais participou.

**O que mudou (git):**

| Commit | Data | Autor | Conteúdo |
|---|---|---|---|
| `69b2887` | 2021-05-11 | Rafael Lima | `app/Http/Middleware/TrustProxies.php`: proxies = '*'; `.env.example`: LOG_CHANNEL de daily para stderr |
| `cad4e26` | 2021-06-08 | Thiago Fonseca | remove `scripts/deploy.sh`, `scripts/crontab`, `scripts/supervisor/horalis-worker.conf` e a seção Deploy do `README.md` |

Na sequência, sem ligação declarada com a migração: `d93c79b` (scheduler, 2021-06-15) e `3f8c39d` (health check, 2021-06-22).

**Por que mudou (rastro):** **sem motivo registrado.** O único texto é:
> "e pra registrar aqui: a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30" (Rafael, SA:105)

Juliana responde "finalmente" (SA:106), o que sugere expectativa anterior, mas não diz qual.

**Não usar como motivo:** Postgres apertado, SMTP lento e disco em 85%. São problemas reais da VPS em 2020, mas nenhuma fonte os liga à mudança.

**Alternativas:** nenhuma registrada.

**Consequências observadas:**
- Banco com disco criptografado: "o banco na AWS já está com criptografia de disco ativada" (DPO, e-mail de 2022-05-03).
- Segunda instância atrás do balanceador em 2021-08-09 (SA:113), que expôs a dependência do disco local (2.6 e 2.7).
- Redis gerenciado reaproveitado para sessões: "que a gente já tem no ElastiCache" (SA:122).
- Conexões viraram restrição: "o limite de conexões do RDS já é uma preocupação hoje" (ata de 2022, opção b).
- Deploy por pipeline (postmortem, Contexto da infraestrutura).
- Manutenção com indisponibilidade: "atualização do RDS agendada pra quinta 22h, uns 10 min de indisponibilidade" (SA:159, 2024-02-07).
- Custo do RDS: depois da unificação do banco, "a conta caiu bastante" (Thiago, SG:104, 2023-10-17, em resposta a SG:103). É efeito posterior, ligado à unificação. **Nunca citar custo como motivo da AWS**: nenhuma fonte o faz. A divergência sobre o motivo da unificação está no dossiê A.
- Existe um ambiente de staging: fora do ar em 2022-09-14 (SA:149 e SA:150) e usado para validar o Laravel 10 em 2023-07-05 (SA:154). Nenhuma fonte diz onde ele roda.
- Contêineres ainda em uso em 2023: o Meilisearch subiria "num container do lado do worker" (SG:67) e foi desligado em 2023-06-07 (SG:81).
- **O scheduler não aparece em nenhum rastro.** SA:105 cita "aplicação e worker"; o postmortem, duas instâncias e um contêiner de worker. Só o compose, o README de 2025 e `d93c79b` mostram o scheduler.

**Situação no HEAD:** vigente **segundo os rastros**; a última evidência é SA:159, de fevereiro de 2024. O repositório não tem infraestrutura como código, pipeline nem configuração de produção. RDS, ElastiCache, balanceador e pipeline **não são verificáveis no código**.

**Relações:** supersedes VPS única. A condição de SA:28 ("se um dia a gente for pra lá a gente revê", sobre a fila) se cumpriu, mas nenhuma fonte mostra a revisão: a fila segue no Redis.

**Needs Input:**
- Por que sair da VPS, por que AWS e quais provedores foram avaliados?
- Quem decidiu e quando?
- Que serviço executa os contêineres da aplicação? Nenhuma fonte diz.
- Como a migração foi feita e houve indisponibilidade?
- Onde está a pipeline?
- Como o agendamento roda em produção desde que o cron da VPS deixou de existir?

---

### 2.6 Anexos no S3 com URL temporária (hipótese 12)

- **Enunciado:** guardar os anexos em bucket S3 privado e entregá-los por URL pré-assinada de curta duração.
- **Primeira menção:** SA:121, 2021-08-10 11:05. **Data proposta:** 2021-08-10.
- **Decisores:** Rafael Lima (definiu), Thiago Fonseca (bucket, disco, migração), Juliana Prado (código).

**Situação anterior:** disco local, em storage/app/anexos, desde `33e9bfb` (2019-06-07, Juliana). Sem motivo nem alternativa registrados.

**O que mudou (git):**

| Commit | Data | Autor | Conteúdo |
|---|---|---|---|
| `72295a3` | 2021-08-10 10:40 | Thiago Fonseca | driver do S3 em `composer.json`, minio em `docker-compose.yml`, `.env.example` |
| `1eec607` | 2021-08-11 | Juliana Prado | `app/Anexos/ArmazenamentoAnexos.php`; `app/Http/Controllers/AnexoController.php` passa a redirecionar |
| `220dd2e` | 2021-08-12 | Thiago Fonseca | `app/Console/Commands/MigrarAnexosParaS3.php` |
| `6ac7756` | 2021-08-24 | Juliana Prado | corrige o content-type no upload |
| `e1f518b` | 2021-09-14 | Marcos Teixeira | `tests/Feature/AnexoTest.php` |
| `d7a7363` | 2022-08-09 | Thiago Fonseca | remove o comando de migração e o disco `anexos` |
| `d83fcc2` | 2022-09-15 | Thiago Fonseca | adaptação ao Flysystem 3; o disco passa a lançar exceção |

**Por que mudou (rastro):** a segunda instância quebrou os downloads.
- Sintoma: "o exame que a recepção subiu de manhã dá 404 quando abre" (Marcos, SA:114), "uma vez sim uma vez não" (SA:115).
- Causa: "anexo vai pra storage/app/anexos, disco local do servidor. upload caiu numa instância e o download na outra" (Juliana, SA:116).
- Decisão: "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo nunca fica público" (Rafael, SA:121).

**Alternativas:** nenhuma registrada. Disco compartilhado ou afinidade de sessão não aparecem nas fontes: **não incluir**.

**Consequências observadas:**
- "anexos copiados (uns 41 mil arquivos), sessão no redis, duas instâncias de volta no balanceador" (SA:131, 2021-08-18).
- "testei upload e download alternando instância, tudo ok" (SA:132).
- Arquivos locais conferidos e apagados em 2021-08-19 (SA:133 e SA:134).
- O content-type precisou de correção uma semana depois (`6ac7756`).
- O desenvolvimento passou a depender de um S3 local (`72295a3`) e de um endpoint público separado para as URLs (`1eec607`).

**Situação no HEAD:** vigente.
- Validade de 10 minutos: `app/Anexos/ArmazenamentoAnexos.php:16`
- Caminho com clínica e agendamento: `app/Anexos/ArmazenamentoAnexos.php:21`
- URL temporária: `app/Anexos/ArmazenamentoAnexos.php:41` a `:47`
- Download exige login e clínica: `routes/web.php:21` e `:31`; redirecionamento em `app/Http/Controllers/AnexoController.php:30`
- Disco: `config/filesystems.php:47`

**Relações:** depends on AWS (o S3 é serviço da AWS, e a migração já estava concluída, SA:105; relação inferida, nenhuma fonte a declara). Relates to sessões no Redis (mesma causa).

**Needs Input:**
- Outras soluções foram consideradas?
- Por que 10 minutos? O Slack diz só "poucos minutos".
- O bloqueio público, a criptografia e a role de SA:123 continuam ativos? SA:127 confirma apenas a criação.

**Divergência:** `72295a3` é de 10:40, 25 minutos **antes** da decisão no Slack (11:05) e no mesmo minuto em que o problema foi relatado (SA:114). Nenhuma fonte explica. A data do dia não muda.

---

### 2.7 Sessões do painel no Redis (hipótese 13)

- **Enunciado:** guardar as sessões do painel no Redis já existente, e não em arquivo local.
- **Primeira menção:** SA:122, 2021-08-10. **Data proposta:** 2021-08-10.
- **Decisores:** Rafael Lima; execução de Thiago Fonseca.

**Situação anterior:** sessão em arquivo, padrão do Laravel desde `c5c258b`: "A sessão é a padrão do Laravel, em arquivo (`storage/framework/sessions`)" (`docs/ARQUITETURA.md`).

**O que mudou (git):** `4e96d46`, 2021-08-17, Thiago Fonseca.
- `config/session.php`: padrão de file para redis
- `config/cache.php`: padrão de file para redis
- `.env.example`: `SESSION_DRIVER` **e** `CACHE_DRIVER` para redis

**Por que mudou (rastro):**
- "gente sendo deslogada do nada" (Thiago, SA:117).
- "sessão também tá em arquivo, storage/framework/sessions. trocou de instância, perdeu a sessão" (Juliana, SA:118).
- "e no mesmo movimento a sessão vai pro Redis, que a gente já tem no ElastiCache" (Rafael, SA:122).
- "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe" (Rafael, SA:126).

**Alternativas:** nenhuma registrada.

**Por que é separada do S3:**
1. Objetos diferentes: arquivos de paciente e estado de login.
2. Destinos diferentes: S3, novo; Redis, já existente.
3. Commits e autores diferentes: `1eec607` e `220dd2e` contra `4e96d46`.
4. Uma pode mudar sem a outra. "No mesmo movimento" descreve o momento, não uma decisão única.

**Consequências observadas:** duas instâncias de volta em 2021-08-18 (SA:131). O Redis passou a servir "fila e sessões" (postmortem). Nenhuma fonte relata deslogamento depois disso.

**Situação no HEAD:** vigente. `config/session.php:21`, `.env.example:22`. Sem conexão própria (`config/session.php:75`), a sessão usa a conexão padrão do Redis. O cache usa outra conexão, `cache` (`config/cache.php:79`), na base 1 (`config/database.php:146`). Os testes usam array (`phpunit.xml:27`).

**Relações:** depends on fila Redis de 2020, que trouxe o Redis (SA:31; "que a gente já tem", SA:122). Depends on AWS: a migração trouxe o ElastiCache (SA:105), e a sessão foi para o Redis "que a gente já tem no ElastiCache" (SA:122). Relates to S3.

**Needs Input:**
- **Por que o cache mudou junto?** Nenhuma fonte explica. Usos do cache na aplicação, para contexto e **não como motivo**:
  - trava contra lembrete duplicado (`app/Console/Commands/EnfileirarLembretes.php:33`, criada em `8142e75`). A ideia é de 2020-02-12: Juliana pede "uma trava pra não despachar o mesmo lembrete duas vezes" (SA:34) e Marcos propõe "um lock no cache por agendamento" (SA:35);
  - `withoutOverlapping` do agendamento (`app/Console/Kernel.php:15`, desde `d79772d`; combinado em SA:19);
  - limitador de requisições da API (`app/Providers/RouteServiceProvider.php:27`).

  Que os dois últimos usem o cache é comportamento do framework, não algo escrito neste repositório.
- Houve preocupação em manter fila, sessão e cache no mesmo Redis?

**Divergências:**
- SA:126 diz "é só SESSION_DRIVER=redis"; o commit muda também o cache.
- O postmortem lista o ElastiCache "para fila e sessões", sem o cache. O README de 2025 (`dafd64b`) já diz "filas, cache e sessão". O código sustenta o README.

---

## 3. Balanceador e segunda instância

Não há ADR independente sugerida: são parte da AWS e causa de 2.6 e 2.7.

| Data | Fato | Fonte |
|---|---|---|
| 2021-05-11 | aplicação confia em qualquer proxy; log vai para stderr | `69b2887` |
| 2021-08-09 | segunda instância sobe | SA:113 (dito no dia 10: "ontem no fim do dia") |
| 2021-08-10 | anexos 404 e deslogamentos; volta a uma instância | SA:114 a SA:120 |
| 2021-08-18 | duas instâncias de volta | SA:131 |
| 2022-04-12 | duas instâncias confirmadas | postmortem |
| **2023-07-11** | **`40d1dc9` desfaz a confiança em proxies** | `app/Http/Middleware/TrustProxies.php:15` |

**Achado não previsto nas hipóteses.** O upgrade para Laravel 10 (`40d1dc9`, Rafael) trocou `protected $proxies = '*';` por `protected $proxies;`. A mensagem do commit não menciona isso e nenhum rastro comenta. No HEAD não há outro ponto que configure proxies confiáveis. Portanto:
- não citar `$proxies = '*'` como vigente no HLD;
- o efeito em produção é **Needs Input**. O repositório não prova nem o efeito nem a existência atual do balanceador;
- é candidato à seção de riscos do HLD: o limite de 60 requisições por minuto cobre todo o grupo da API (`app/Http/Kernel.php:67`) e usa o id do usuário ou, sem ele, o IP (`app/Providers/RouteServiceProvider.php:28`). É o caso do login do app. O login do painel **não tem limite** (`routes/web.php:14` a `:17`).

**Needs Input:** por que uma segunda instância? Nenhuma fonte dá o motivo (carga, disponibilidade ou outro).

---

## 4. Candidatos descartados

Critério: "Os 3 Es neste trabalho", em `execucao/PLANO.md`. Falta de motivo ou de alternativa não reprova em "evidente".

### 4.1 Duvidoso para o portão: anexos em disco local (2019)

Evidência: `33e9bfb` (2019-06-07, Juliana Prado), que cria o disco `anexos` em `config/filesystems.php`, e a seção Anexos de `docs/ARQUITETURA.md`.

| | A favor de uma ADR | Contra uma ADR |
|---|---|---|
| **Estrutural** | Define onde ficam os exames dos pacientes. Desfazer exigiu bucket, comando próprio e cópia de "uns 41 mil arquivos" (SA:131) | Com uma única VPS, pode ser lido como parte da decisão de hospedagem |
| **Evidente** | Um disco próprio foi criado e documentado. A falta de motivo vira Needs Input | Nenhum rastro mostra discussão: só o commit e a descrição |
| **Estável** | Vigorou de junho de 2019 a agosto de 2021 | Nenhum argumento contrário |

**Leitura:** passa nos três, com "estrutural" discutível. O que pesa contra é o conjunto: o PLANO já está no teto de 16, e o conteúdo cabe no contexto da ADR do S3. Se virar ADR, fica Superseded pela do S3 e outra precisa sair.

### 4.2 Descartados

| Candidato | Evidência | Falha em | Por que fica fora |
|---|---|---|---|
| Scheduler em contêiner próprio | `d93c79b`, 2021-06-15; `docker-compose.yml:44` | **estrutural** | Acrescenta um contêiner, mas só muda quem dispara o mesmo comando, com a mesma imagem. Onze linhas de compose, baratas de desfazer. **Precisa aparecer no HLD e no C2** |
| Health check | `3f8c39d`, 2021-06-22; `routes/web.php:12` | **estrutural** | Uma rota que responde "ok" sem testar banco nem Redis. Nenhuma fonte diz quem a consulta |
| Sentry | `2bc64ae`, 2019-09-10; `4e03756`, 2024-09-24 | **estrutural** | É integração externa e está em uso desde 2019, mas se resume a um pacote, uma configuração e uma chamada em `app/Exceptions/Handler.php`: barato de desfazer. Vai para observabilidade no HLD e para o C1 e o C2 |
| Logs diários e depois em stderr | `abd9fdd`, 2019-08-20; `69b2887` | **estrutural** | Um valor de configuração em `.env.example` |
| S3 local: minio para s3mock | `23ac85a`, 2025-07-08 | **estrutural** | Só afeta o desenvolvimento; o código fala com os dois pela mesma configuração |
| Imagens com tag fixa | `989d7cc`, 2025-11-18 | **estrutural** | Fixa versões, sem mudar componentes |
| Upgrades de Postgres e Redis no compose | `ea99585`, `3962b4f`, `c83bd4a` | **estrutural** | Trocam a versão, não o componente nem o modelo de dados |
| Código dentro da imagem, sem bind mount | `40d1dc9`; `docker/Dockerfile:18` | **estrutural** | Muda a forma de rodar o compose, não os componentes |
| Entrypoint com espera, migrate e seed | `eff7ee9`, 2025-03-11; SA:177 | **estrutural** | Conveniência do compose de desenvolvimento |
| Gzip no nginx | `239b90b`, 2024-11-12 | **estrutural** | Duas diretivas e a versão da imagem |
| Remoção do mailhog | `9ca4b39`, 2024-06-11 | **estrutural** | Serviço de desenvolvimento |
| `X-Clinica` e sua remoção | SA:95; `e75f608`; `9356b12` | **estrutural** | Foi escolhido e vigorou 16 meses, então passa nos outros dois. Mas é um detalhe da autenticação: saiu com a remoção de um middleware e a troca de uma linha de rota. Ver 2.4 |
| API em GraphQL | `docs/ARQUITETURA.md`, Próximos passos; `fd9a487` | **estável** | Plano nunca implementado: `git log -S GraphQL` só acha o documento. O app saiu com REST. Sobre o React Native do mesmo plano, nenhuma fonte confirma como o app foi feito |
| Microsserviço de agenda em 2020 | `docs/ARQUITETURA.md`, Próximos passos; `fd9a487` | **estável** | Plano nunca implementado; a agenda segue no monólito, em `app/Agenda/Disponibilidade.php` |

---

## 5. Combinado no Slack e o que saiu no código

| Combinado | Código | Situação |
|---|---|---|
| REST em /api/v1, no monólito (SA:82, SA:93) | `routes/api.php:8` | igual |
| Um token por dispositivo (SA:93) | nome opcional, sem unicidade | **parcial** |
| Revogar é apagar a linha (SA:91) | nenhum código revoga | **não implementado no repositório** |
| Slug no login e em `X-Clinica` (SA:95) | feito em `e75f608`; header removido em `9356b12` | feito, depois alterado |
| URL expira em poucos minutos (SA:121) | 10 minutos | igual |
| Só `SESSION_DRIVER` muda (SA:126) | cache mudou junto | **diferente** |
| minio no compose (SA:125) | feito em `72295a3`; hoje é s3mock | feito, depois trocado |
| Comando copia e atualiza o caminho (SA:128) | igual, com modo dry-run (`220dd2e`) | igual |
| Role só com put/get no bucket (SA:123) | fora do repositório | **não verificável** |
| Deploy na segunda, dia 16 (SA:129) | nenhuma fonte registra o deploy do dia 16. O commit das sessões é do dia 17 e a conclusão foi relatada no dia 18 (SA:131) | **não verificável** |
| PR de push notification, "toca só na api" (SA:136, 2021-11-03) | nenhum rastro no git | **sem evidência de merge** |
| Link do Postman no README "arrumei" (SA:138 e SA:139, 2022-01-19) | nenhuma versão do `README.md` contém Postman e não há commit nessa data | **divergente** |

Sobre os dois últimos: não citar push notification nem o contrato no Postman como parte da arquitetura.

---

## 6. Divergências entre documento antigo e código

`docs/ARQUITETURA.md` não muda desde `dd800dc` (2019-07-03). No recorte C, deixaram de valer: VPS única, cron do servidor, `scripts/deploy.sh`, anexos em disco, sessão em arquivo, download servido pelo Laravel, mailhog e "Os pacientes não acessam o sistema".

Os "Próximos passos" são outro caso: GraphQL e o microsserviço de agenda **nunca foram implementados**, logo nunca valeram. O app do paciente existe, mas consome REST (SA:93).

---

## 7. Notas para o HLD e o C4 (relação com o dossiê D)

- O compose do HEAD tem sete serviços: nginx, app, worker, scheduler, postgres, redis e s3 (`docker-compose.yml:11` a `:76`).
- O compose é de **desenvolvimento**. A topologia de produção vem só dos rastros, e o postmortem não menciona o scheduler ao descrevê-la.
- Fila, cache e sessão dividem o mesmo Redis.
- O health check do contêiner `app` testa um arquivo (`docker-compose.yml:35`), não a rota /health.
- Riscos candidatos, todos verificados no código: proxies não confiáveis desde `40d1dc9`; tokens sem expiração nem revogação; login do painel sem limite de tentativas; /health não verifica dependências.
- CORS aberto a qualquer origem (`config/cors.php`), sem envio de credenciais.

---

## 8. Sugestões de conferência manual

1. `git show 40d1dc9 -- app/Http/Middleware/TrustProxies.php`: a confiança em proxies some no upgrade.
2. `git show 4e96d46`: o cache muda junto com a sessão.
3. `git show 9356b12 -- routes/api.php`: a ordem declarada dos middlewares se inverte.
