# Dossiê A: fundação e tenancy

HEAD investigado: `683762f`. Histórico: 163 commits, sem merges; percorrido por inteiro pelos títulos e aberto com `git show` nos commits do recorte.
Rastros lidos inteiros: `contexto/LEIA-ME.md`, as duas atas, `contexto/emails/2022-05-03-dpo-criptografia.md`, `contexto/slack/arquitetura.md`, `contexto/slack/geral.md`, `docs/ARQUITETURA.md`, `docs/postmortems/2022-04-12-deploy-travado.md`.
A aplicação não foi executada. O que é dedução a partir do código está marcado como **[leitura de código]**.

Abreviações: AK = `contexto/atas/2019-04-02-kickoff-tecnico.md`; AT = `contexto/atas/2022-05-20-reuniao-tenancy.md`; EM = `contexto/emails/2022-05-03-dpo-criptografia.md`; PM = `docs/postmortems/2022-04-12-deploy-travado.md`; ARQ = `docs/ARQUITETURA.md`; SA = `contexto/slack/arquitetura.md`; SG = `contexto/slack/geral.md`. O número depois de `:` é a linha.

## 0. Veredito das hipóteses

| # | Hipótese | Veredito |
|---|---|---|
| 1 | Monólito Laravel com Blade | Confirmada. Há **dois** commits na véspera da ata: `c5c258b` e `92b00f0` |
| 2 | PostgreSQL | Confirmada. Nenhuma fonte dá o motivo nem alternativas: Needs Input |
| 3 | Um schema por clínica | Confirmada. Substituída pela 15 |
| 14 | Criptografia de CPF e notas clínicas | Confirmada. Decidida em 2022-05-04, antes da reunião de 20/05 |
| 15 | Schema único com `tenant_id` | Confirmada, com ajuste: Helena atribui o motivo ao custo; Thiago responde "sim" e só detalha que a conta **caiu** |

## 1. Respostas diretas às perguntas

### 1.1 O que o primeiro commit já trazia antes da ata do kickoff?

`c5c258b` (2019-04-01 10:12, Rafael Lima, 91 arquivos), um dia antes da reunião de 2019-04-02 14h:

- `composer.json`: `laravel/framework` 5.8.*, PHP ^7.1.3, descrição "Agendamento para clínicas.";
- `docker-compose.yml`: serviços app, nginx 1.15, **postgres:11** e mailhog;
- `docker/Dockerfile`: `php:7.3-fpm` com extensões `pdo_pgsql` e `pgsql`;
- `.env.example`: `DB_CONNECTION=pgsql`, `QUEUE_CONNECTION=sync`, `SESSION_DRIVER=file`;
- `config/database.php`: conexão padrão `pgsql`, com schema `public`;
- o front-end do skeleton (`package.json`, `webpack.mix.js`, componente Vue em `resources/js/`).

`92b00f0` (2019-04-01 16:40, Rafael Lima) apaga esse front-end: "remove frontend do skeleton, vamos de blade puro".

Conclusão: Laravel, Blade e PostgreSQL já estavam no repositório antes da reunião que registra a escolha. Nada de tenancy existia ainda.

### 1.2 O motivo do PostgreSQL aparece em alguma fonte?

**Não.** A única menção à escolha é AK:47: "Banco: Postgres (o Rafael já deixou configurado)". ARQ:23 diz só "O banco é PostgreSQL". SA:25 fala do Postgres como restrição na discussão da fila, não como escolha. Busquei "postgres" em `contexto/` e nas mensagens de commit: nada mais trata do porquê.

### 1.3 A ordem "criptografia antes da unificação" foi cumprida nos commits?

**Sim, na ordem dos commits:**

| Data | Commit | Fase |
|---|---|---|
| 2022-05-10 | `1be1d22` | casts `encrypted` |
| 2022-05-12 | `98ff77d` | `cpf_hash` e busca |
| 2022-05-17 | `1896d92` | comando de conversão |
| 2022-05-20 | (ata) | unificação escolhida |
| 2022-05-24 | `0b019de` | testes da criptografia |
| 2022-06-07 | `396964c` | primeiro commit da unificação |
| 2022-06-14 | `f60eb60` | comando de cópia |
| 2022-06-25 (sáb.) | SA:147 | janela em produção |
| 2022-06-28 | `827b1b7` | remoção do schema por clínica |

**O que não está provado:** que a conversão terminou em todos os schemas antes da janela. AT:72: "Falta confirmar que o comando de conversão rodou em todos os schemas sem pendência." O prazo era 2022-05-27 (AT:78) e nenhuma fonte registra a confirmação. O comando de cópia `f60eb60` também não verifica se os dados estão criptografados; ele só recusa schemas sem a coluna `convenio`.

### 1.4 O que a ata de 2022-05-20 combinou e saiu diferente no código?

| Combinado | O que o código mostra |
|---|---|
| "os jobs carregam o `tenant_id` no payload" (AT:52, AT:81) | O contrário. O job **já levava** `tenantId` desde `2fb26b9` (2020-02-13), e a unificação **o retirou** em `827b1b7`. No HEAD só há `agendamentoId` (`app/Jobs/EnviarLembreteAgendamento.php:23`) |
| Na API, o middleware identifica a clínica pelo token (AT:52), com prazo 2022-06-10 e Beatriz como responsável (AT:81) | `827b1b7` (Rafael, 28/06) criou `app/Http/Middleware/IdentificarTenantPorCabecalho.php`, que lia o header `X-Clinica`. O token só passou a valer em `9356b12` (Beatriz, 2022-07-12) |
| Comando de cópia "com verificação de contagem por tabela" (AT:82) | `f60eb60` só **imprime** quantas linhas leu; não conta o destino nem compara. SA:147 relata "contagens batendo em todas as tabelas", sem dizer como foram conferidas |
| Testes para "nenhuma rota, consulta ou job" (AT:83) | `f61f605` cobre painel, CPF, anexo e criação; `9356b12` acrescenta a API. Não há teste de isolamento de **job** em `tests/Feature/Tenancy/`, nem no HEAD |
| Prazo dos testes: 2022-06-14, por Marcos e Beatriz | `f61f605` é de 2022-06-21, só de Marcos |
| "todas as tabelas de clínica passam a ter `tenant_id`" (AT:50) | Sete tabelas receberam a coluna, **nullable** (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:23`). `personal_access_tokens`, que ficava no schema da clínica, voltou ao `public` sem a coluna |

O código também fez coisas que a ata **não** menciona:

- os tokens do app não foram copiados. O próprio comando avisa: "Os tokens do app não são copiados: os pacientes vão precisar entrar de novo." (`f60eb60`);
- os ids foram gerados de novo e as chaves estrangeiras remapeadas (`f60eb60`);
- `827b1b7` removeu também `tenants:criar`, sem substituto. No HEAD, `Tenant::create` só aparece em seeders e testes;
- `827b1b7` tornou o CPF obrigatório **na validação do servidor** (era `nullable`; o campo do formulário já tinha `required` desde `f29ed12`), passou a recusar CPF repetido na clínica e a exigir e-mail único por clínica.

Foi cumprido como combinado: trait `BelongsToTenant`, escopo global, middleware para o painel, fim do `tenants:migrate`, prazos de 10/06 para trait e migrations, e o do comando de cópia (14/06).

### 1.5 Quem decidiu a criptografia, e quando?

1. **2022-05-02:** call entre Paula, Rafael e Helena. Só se sabe por EM:12: "Obrigada pela explicação na call de ontem". Não há registro do conteúdo.
2. **2022-05-03 17:42:** Paula Mendes (DPO externa) **recomenda** (EM:16-26).
3. **2022-05-04 09:15:** Rafael Lima **aceita** (EM:52): "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu."
4. **2022-05-04 09:21:** Rafael comunica o time (EM:65).
5. **2022-05-10 a 05-17:** commits. **2022-05-20:** a ata repete como condição, não como decisão nova.

Decisor: Rafael, por orientação de Paula. Helena estava no thread, mas não há resposta dela. Data proposta: **2022-05-04**.

### 1.6 Motivo da unificação: o que cada fonte diz

| Data | Quem | Texto literal | Origem |
|---|---|---|---|
| 2022-04-14 | Thiago (autor do postmortem) | "O tempo total é a soma do tempo de cada schema, e cresce com o número de clínicas." e a ação "Avaliar o modelo de multi-tenancy (responsável: Rafael)" | PM:57, PM:80 |
| 2022-05-20 | Ata (redação de Marcos) | "A migration passa a rodar uma vez só, independentemente do número de clínicas, e o deploy deixa de ter estado misto" | AT:55 |
| 2022-05-20 | Ata, sobre a economia citada por Thiago | "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy." | AT:62 |
| 2023-10-17 15:00 | Helena | "o custo de infra caiu bem desde o ano passado, né? a unificação do banco foi pra economizar no RDS" | SG:103 |
| 2023-10-17 15:04 | Thiago | "sim, a conta caiu bastante depois disso" | SG:104 |
| 2023-10-17 15:05 | Helena | "perfeito, vou colocar no slide" | SG:105 |

**Fonte sugerida: a ata de 2022-05-20.** Foi escrita no dia da decisão, por um participante, e trata do custo explicitamente para negá-lo. O postmortem, escrito cinco semanas antes, aponta o mesmo problema. Ele não é uma fonte independente: originou a reunião (AT:12), e o autor (Thiago) e os revisores (Rafael e Juliana, PM:6) participaram dela. A mensagem de Helena veio 17 meses depois, para uma apresentação ao conselho, e ela não consta entre os participantes da reunião (AT:7). Helena não estava alheia ao assunto: participou da consulta à DPO em maio de 2022 (EM:6, EM:10-12). O e-mail, porém, trata de LGPD e não diz o motivo da unificação. LEIA-ME:15 avisa: "As pessoas falam de memória."

Cuidado ao redigir: o "sim" de Thiago é ambíguo. Pode confirmar a queda do custo ou o motivo. Ele estava na reunião e foi quem citou a economia como efeito colateral. O que a fala dele sustenta com segurança é a **consequência**: a conta caiu.

Outras menções tardias à unificação: SG:32-33 (2022-11-08, origem do bug de fuso). Nenhuma fala do motivo.

## 2. Decisões

### A1. Monólito PHP/Laravel com telas em Blade, sem front-end separado (hipótese 1)

- **Primeira menção:** `c5c258b`, 2019-04-01.
- **Data proposta:** 2019-04-02, AK:34 ("**Decidido:** um monólito em **PHP com Laravel**, com as telas renderizadas no servidor em **Blade**. Sem front-end separado.").
- **Decisores:** a ata lista Helena Duarte, Rafael Lima e Juliana Prado como participantes e não atribui a escolha a um deles.
- **Commits:**
  - `c5c258b`, 2019-04-01, Rafael Lima: `composer.json`, `docker/Dockerfile`, `docker-compose.yml`, `config/`;
  - `92b00f0`, 2019-04-01, Rafael Lima: remove `package.json`, `webpack.mix.js`, `resources/js/app.js` e outros;
  - `5a498bb`, 2019-04-04, Juliana Prado: `resources/views/layouts/painel.blade.php`, `public/css/painel.css`.
- **Motivo (AK:38-40):**
  - "o time (Rafael e Juliana) domina PHP e Laravel e já entregou projetos assim";
  - "com três meses de prazo, não há espaço para aprender stack nova nem para manter dois projetos (API + front)";
  - "as telas do MVP são formulários e listagens, sem necessidade de interface muito dinâmica".
- **Alternativa:** "back-end em Node com uma SPA em React", descartada "porque ninguém do time tem experiência real com essa combinação e o prazo do MVP não comporta a curva de aprendizado" (AK:42-43).
- **Consequências observadas:**
  - MVP no ar em 2019-07-01 para as três parceiras (SA:9), dentro do prazo de "começo de julho" (AK:28);
  - em 2021 não havia API para o app: "vou precisar de uma API. hoje tudo é Blade, né?" (SA:81), e ela nasceu no mesmo monólito: "a api mora no mesmo monolito, em routes/api.php" (SA:82).
- **Situação no HEAD:** vigente. Laravel ^10.10 e PHP ^8.2 em `composer.json`; telas em `resources/views/`; sem `package.json`.
- **Relações:** relates to API REST v1 (dossiê C), que reutilizou o monólito.
- **Needs Input:** se as alternativas foram discutidas antes de `c5c258b`; se outros frameworks PHP foram considerados; se a revisão que Rafael cogitou "se houver app ou front mais rico" (AK:43) aconteceu quando o app surgiu.
- **Divergências:**
  1. a ata apresenta a escolha como tomada em 02/04, mas o repositório já a trazia em 01/04;
  2. AK:78 lista como pendência "criar repositório, projeto Laravel" até 05/04, e o commit inicial já existia;
  3. ARQ:69-70 planeja API GraphQL e um microsserviço de agenda em 2020. O histórico não tem nenhum dos dois; a API é REST.

### A2. PostgreSQL como banco de dados (hipótese 2)

- **Primeira menção:** `c5c258b`, 2019-04-01.
- **Data proposta:** 2019-04-02, AK:47. Alternativa igualmente sustentada: 2019-04-01, por `c5c258b`; a ata diz que já estava configurado. Usar a mesma data em A1, A2 e A3 evita problema de ordenação.
- **Decisor:** as fontes só sustentam que Rafael configurou o banco.
- **Commits:** `c5c258b`: `docker-compose.yml` (postgres:11), `.env.example`, `config/database.php`, `docker/Dockerfile`.
- **Motivo:** **ausente em todas as fontes.** Needs Input.
- **Alternativas:** **ausentes em todas as fontes.** Needs Input. Não preencher com MySQL.
- **Consequências observadas:**
  - o isolamento de 2019 usou schemas e `search_path` (`7a4da6a`; SA:5);
  - o banco dividia a VPS e pesou na escolha da fila: "isso pesaria no Postgres, que já fica apertado na VPS de tarde" (SA:25);
  - mudou de hospedagem sem mudar de tecnologia: saiu da VPS (ARQ:63) para o RDS. "a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá" (SA:105, 2021-06-07). O postmortem confirma: "Postgres gerenciado na AWS (RDS), uma instância" (PM:27). O RDS só aparece nos rastros; no compose, o banco é um contêiner;
  - a RLS "do Postgres" foi avaliada e rejeitada em 2022 (AT:35-44);
  - parte do bug de 2022-11-08 veio do `now()` do banco: "a consulta usa o `now()` do Postgres, que roda em UTC" (SG:31).
- **Situação no HEAD:** vigente. `config/database.php:66-79`; imagem 16.15-alpine no `docker-compose.yml`; busca com `ilike` em `app/Http/Controllers/PacienteController.php:18`.
- **Relações:** relates to A3; relates to migração para a AWS (dossiê C), que levou o banco para o RDS. Nenhuma fonte diz que o Postgres foi escolhido **por causa** dos schemas; não afirmar isso.
- **Needs Input:** motivo; alternativas; versão em produção (o compose é só desenvolvimento, e SA:159 cita uma "atualização do RDS" sem versão).

### A3. Isolamento por um schema do PostgreSQL por clínica (hipótese 3)

- **Primeira menção:** AK:57, 2019-04-02. **Data proposta:** 2019-04-02.
- **Decisores:** participantes da ata. Origem da exigência: advogado Dr. Otávio, trazida por Helena (AK:55). Execução com Rafael (AK:62, AK:70).
- **Commits:**
  - `3b304c1`, 2019-05-06, Rafael Lima ("wip tenancy"): `app/Models/Tenant.php`, `app/Tenancy/GerenciadorSchemas.php`, `database/migrations/2019_05_06_140000_create_tenants_table.php`. `usar()` ainda é um TODO;
  - `7a4da6a`, 2019-05-08, Rafael Lima: `app/Http/Middleware/DefinirSchemaTenant.php`, troca efetiva do schema da conexão, migrations movidas para `database/migrations/tenant/`;
  - `797ec44`, 2019-05-10, Rafael Lima: `app/Console/Commands/TenantsMigrate.php`;
  - `a9fcba1`, 2019-05-14, Juliana Prado: `app/Http/Controllers/AgendamentoController.php`;
  - `47031f4`, 2019-05-17, Rafael Lima: `app/Console/Commands/CriarTenant.php`;
  - manutenção: `6d40f5d` (2019-11-05, progresso), `827eee1` (2020-12-02, segue se um schema falhar), `d2bbdab` (2022-04-20, Juliana, tempo por schema).
- **Motivo:** AK:55: o advogado "recomendou que os dados de cada clínica fiquem isolados uns dos outros da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma clínica para outra."
- **Alternativa:** "banco único com uma coluna `clinica_id` em cada tabela", descartada "pelo risco de vazamento de dados entre clínicas: basta uma consulta sem o filtro para mostrar dados de outra clínica" (AK:59-60). É, em essência, o modelo adotado em 2022.
- **Consequências observadas:**
  - positiva: funcionou com dois schemas em teste (SA:5); no incidente de 2022, "Não houve perda nem vazamento de dados." (PM:23, sem atribuir isso ao schema);
  - negativa, prevista na ata: necessidade de comandos próprios para migrar e criar schemas (AK:62);
  - negativa: dúvidas de onde pôr tabelas técnicas. Fila: "em qual schema essa tabela ficaria" (SA:26). Tokens: "a tabela personal_access_tokens fica em qual schema?" (SA:94), o que levou ao header `X-Clinica` (SA:95);
  - negativa, a principal: tempo de migration crescente. "Em 2020, com cerca de 60 clínicas, uma migration parecida levava uns 10 minutos, e ninguém percebeu a curva." (PM:57). Em 2022-04-12, 380 schemas e cerca de 5h30.
- **Situação no HEAD:** **não existe mais.** Removido em `827b1b7`. A linha `'search_path' => 'public'` em `config/database.php:77` é configuração fixa da conexão, não troca por clínica.
- **Relações:** superseded by A5. relates to A2, à fila Redis (dossiê B) e ao Sanctum (dossiê C).
- **Needs Input:** por que não um banco por clínica em 2019, opção que só aparece em 2022; se o time estimou um limite de clínicas; se o advogado chegou a avaliar a solução escolhida.
- **Divergências:**
  1. AK:55 atribui ao advogado um **princípio** (isolar da forma mais forte viável); ARQ:28 atribui a ele o próprio mecanismo: "O isolamento por schema existe por causa da LGPD. [...] Essa foi a orientação do advogado da empresa." A ata é do dia e mais precisa;
  2. a ordem de execução do `tenants:migrate` (ver seção 3).

### A4. Criptografia de CPF e notas clínicas na aplicação, com hash com chave para busca (hipótese 14)

- **Primeira menção:** EM:16, 2022-05-03. **Data proposta:** 2022-05-04, EM:52.
- **Decisores:** Rafael Lima, por orientação de Paula Mendes.
- **Commits:**
  - `1be1d22`, 2022-05-10, Rafael Lima: `app/Models/Paciente.php`, `app/Models/Agendamento.php` (casts `encrypted`), `database/migrations/tenant/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php`, telas de agendamento e ficha;
  - `98ff77d`, 2022-05-12, Juliana Prado: `app/Criptografia/HashCpf.php` (HMAC-SHA256), `config/app.php`, `.env.example`, migration de `cpf_hash`, rota de busca;
  - `1896d92`, 2022-05-17, Rafael Lima: `app/Console/Commands/CriptografarDadosPacientes.php`;
  - `0b019de`, 2022-05-24, Marcos Teixeira: `tests/Feature/CriptografiaTest.php`, `tests/Unit/HashCpfTest.php`;
  - depois: `827b1b7` tirou do comando o laço por schema.
- **Motivo:**
  - EM:14: unificar "não é proibido, mas muda o nível de proteção que hoje vem "de graça" pela separação";
  - EM:20: "qualquer pessoa ou rotina com acesso ao banco, ou uma consulta mal escrita que traga registros de outra clínica, enxerga os dados em texto claro."
  - hash, EM:23: "sempre dá o mesmo resultado para o mesmo CPF mas não permite voltar ao número".
- **Alternativas nas fontes:**
  - só a criptografia em repouso do banco: "não basta" porque "Não protege contra acesso pela aplicação nem contra consultas" (EM:19-20);
  - fazer junto com a unificação ou depois: "Não recomendo fazer as duas coisas ao mesmo tempo nem "criptografar depois"" (EM:26);
  - outros algoritmos ou bibliotecas: nenhuma fonte.
- **Consequências observadas:**
  - a busca por CPF compara o hash do valor informado (`app/Http/Controllers/PacienteController.php:71`), portanto é por igualdade;
  - a coluna `cpf` virou `text`, e foi preciso converter os dados existentes;
  - o hash passou a sustentar a checagem de CPF repetido (`827b1b7`; hoje `PacienteController.php:55`);
  - há uma segunda chave a administrar, `CPF_HASH_KEY` (`config/app.php:133`);
  - custo de desempenho: nenhuma fonte mede.
- **Situação no HEAD:** vigente. `app/Models/Paciente.php:36` e `:42-49`, `app/Criptografia/HashCpf.php:15`.
- **Relações:** A5 depends on A4 (AT:66: "A unificação só começa depois que estiver em produção a criptografia de campos").
- **Needs Input:** confirmação da conversão em todos os schemas; se o RIPD foi atualizado (EM:30, AT:86); se o acesso direto ao banco foi restringido e registrado (EM:32); onde as chaves de produção ficam e se há plano de rotação; por que só esses dois campos, e não telefone, e-mail ou anexos.
- **Divergências e achados:**
  1. o e-mail e a ata tratam as notas clínicas como dado em uso. A coluna existia desde `fb963ec` (2019-04-18), mas antes de `1be1d22` a busca por `notas_clinicas` no repositório só acha a migration. O campo de tela e a gravação surgem no **mesmo commit** da criptografia. As fontes não dizem se havia notas gravadas por outro meio;
  2. EM:22-23 diz que a busca por CPF "precisa continuar funcionando" e que "a recepção busca paciente por CPF o tempo todo". No git, essa busca **nasce** em `98ff77d`: antes dele, a tela e o `PacienteController` só buscavam por nome, e nenhum commit anterior traz busca por CPF. As fontes não dizem como a recepção buscava por CPF até então;
  3. EM:52 diz que "A Juliana já começou a olhar a parte de código"; o commit dos casts é de Rafael, e o do hash, de Juliana. AT:72 credita os dois;
  4. AT:72 diz que casts e hash estão "em produção desde 17/05". O git confirma os commits de 10 e 12/05, mas não o deploy;
  5. `d7a7363` (2022-08-09, "remove comandos de migração já executados") apagou os comandos de anexos e de cópia dos schemas, mas `pacientes:criptografar` continua no HEAD. Nenhuma fonte explica.

### A5. Schema único com coluna `tenant_id` e escopo global na aplicação (hipótese 15)

- **Primeira menção:** a avaliação do modelo nasce em PM:80 (2022-04-14); a ideia de juntar os dados aparece em EM:14 (2022-05-03); a opção completa, em AT:46.
- **Data proposta:** 2022-05-20, AT:55 ("**Escolhida.**").
- **Decisores:** proposta de Rafael Lima e Marcos Teixeira (AT:48); participaram também Juliana Prado, Thiago Fonseca e Beatriz Nogueira.
- **Commits:**
  - `396964c`, 2022-06-07, Rafael Lima: `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantContext.php`, `app/Tenancy/TenantScope.php`, oito models;
  - `e75b0d0`, 2022-06-08, Rafael Lima: `app/Http/Middleware/IdentificarTenant.php`, `routes/web.php`;
  - `08fab1a`, 2022-06-09, Marcos Teixeira: migrations de volta a `database/migrations/` e `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`;
  - `f60eb60`, 2022-06-14, Rafael Lima: `app/Console/Commands/UnificarSchemas.php`;
  - `f61f605`, 2022-06-21, Marcos Teixeira: `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`;
  - `827b1b7`, 2022-06-28, Rafael Lima (26 arquivos): remove `GerenciadorSchemas`, `DefinirSchemaTenant`, `TenantsMigrate` e `CriarTenant`; adapta job, comandos, controllers e anexos; remove a coluna `tenants.schema`;
  - `9356b12`, 2022-07-12, Beatriz Nogueira: API identifica a clínica pelo dono do token;
  - `d7a7363`, 2022-08-09, Thiago Fonseca: remove `UnificarSchemas`;
  - `e5cb391`, 2024-09-10, Camila Rocha: `tests/Feature/Tenancy/IdentificarTenantTest.php`.
- **Contexto:** AT:16-17: o tempo de migration cresce com o número de clínicas ("hoje 380, a previsão comercial é passar de 600 até o fim de 2023") e o deploy tem "um estado misto".
- **Motivo:** ver 1.6.
- **Alternativas (AT:23-44):**
  - **(a) manter schemas com migrations em paralelo.** Protótipo de Juliana: de 5h30 para "perto de 50 minutos". Caiu porque "Só reduz o tempo; não muda a natureza do problema";
  - **(b) um banco por clínica.** "Piora o problema de migração" e complica "o custo e a gestão de conexões";
  - **(c) schema único com RLS.** Caiu porque "conflita com o pool de conexões" e "ninguém do time domina RLS". Rafael registrou que "pode ser revisitada".
- **Riscos discutidos na ata, com mitigação (AT:57-60):**
  - consulta que fuja do escopo global (SQL cru, `DB::table`, `withoutGlobalScopes`) pode trazer dados de outra clínica. Mitigações: testes de isolamento na suíte e "revisão obrigatória de qualquer uso de `withoutGlobalScopes` ou `DB::table`" (AT:59). Os testes existem (`f61f605`, `9356b12`), com a lacuna dos jobs (seção 1.4). Da revisão obrigatória não há registro além da ata;
  - a separação física deixa de existir, "o que aumenta o peso dos dados sensíveis em texto claro" (AT:60). Mitigação: a condição de só unificar com a criptografia em produção (AT:66), que é a A4.
- **Consequências observadas:**
  - positiva: `php artisan migrate` único. A tabela `lista_espera`, de 2023, nasceu em uma só migration, com `tenant_id` obrigatório (`database/migrations/2023_08_08_152000_create_lista_espera_table.php:13`);
  - positiva: "a conta caiu bastante depois disso" (SG:104). Efeito, não motivo;
  - positiva: janela concluída com "contagens batendo em todas as tabelas" (SA:147);
  - contexto de escala: 900 clínicas ativas em 2025-02-03 (SG:125). Nenhuma fonte liga isso à unificação;
  - negativa: a reescrita do `lembretes:enfileirar` em `827b1b7` trocou `now()` do PHP por `now()` do banco e adiantou os lembretes em 3 horas. Descoberto em 2022-11-08 e corrigido em `81c9949`. Marcos: "isso veio na reescrita do comando na unificação, em junho?" Juliana: "veio." (SG:32-33);
  - fato sobre a cobertura: `827b1b7` apagou `tests/Feature/LembretesTest.php`, o único teste do `lembretes:enfileirar`. O comando só volta a ter teste em `81c9949` (2022-11-08), com `tests/Feature/Lembretes/EnfileirarLembretesTest.php`. Nenhuma fonte comenta a remoção;
  - negativa: pacientes do app precisaram entrar de novo (aviso do comando em `f60eb60`). Nenhum rastro comenta o impacto;
  - negativa: o isolamento passou a depender da aplicação (AT:59-60).
- **Situação no HEAD:** vigente. `app/Tenancy/`, `app/Http/Middleware/IdentificarTenant.php`, `routes/web.php:21`, `routes/api.php:11`.
- **Relações:** supersedes A3; depends on A4. relates to Sanctum e `X-Clinica` (dossiê C), à fila e ao job de lembrete (dossiê B) e às chaves de anexo `tenants/<id>/...` (dossiê C).
- **Needs Input:**
  - resultado e tempo do ensaio (AT:84) e o plano de volta (AT:85);
  - como foi a virada entre a cópia de 25/06 e o commit de 28/06;
  - se os schemas `clinica_<slug>` antigos foram apagados. Não há `DROP SCHEMA` no histórico;
  - por que a coluna ficou nullable;
  - por que o `tenant_id` saiu do payload do job, contra a ata;
  - por que a API manteve o `X-Clinica` até 12/07;
  - como se cria uma clínica desde a remoção do `tenants:criar`;
  - se a instância do RDS foi de fato reduzida.
- **Divergências:**
  1. motivo da escolha (seção 1.6);
  2. ata e código (seção 1.4);
  3. **datas:** a janela foi no sábado, 25/06 (SA:147), mas o commit que tira o `search_path` é de 28/06. Na `main` do dia da janela (`f61f605`), o painel ainda usava `tenant.schema` **e** `tenant` (`routes/web.php:21`). **[leitura de código]** Nesse estado, as consultas iriam para as tabelas do schema da clínica, que não tinham `tenant_id`. As fontes não dizem que versão estava em produção no intervalo.

## 3. O incidente de 2022-04-12

Não é decisão; é o gatilho da A5.

- **Mudança:** `bc6e413` (2022-04-11, Beatriz Nogueira) adiciona `convenio` a `agendamentos`, com índice, em `database/migrations/tenant/`.
- **Duração:** 10h12 às 15h44, 380 schemas, cerca de 50 s por schema (PM:17, PM:42; SA:140-141).
- **Impacto:** erro 500 no painel e na API, 112 chamados, cerca de 1.900 lembretes atrasados e 300 não enviados (PM:18-22).
- **Causas (PM:57-59):** migration em sequência; código publicado antes da migration; release em horário comercial.
- **Decisão no meio do incidente:** não fazer rollback (PM:44, PM:66).

**Divergência entre postmortem e código:** PM:18 diz que a execução seguia a "ordem alfabética do slug", e PM:46 registra que Helena passou a "informar previsão por letra do nome da clínica". O comando em vigor (versão de `827eee1`) usa `Tenant::orderBy('id')`, e assim ficou de `797ec44` até a remoção. Pelo código do repositório, a ordem era por id; nenhuma fonte explica a diferença.

**Situação das ações (PM:80-85):**

| Ação | Evidência |
|---|---|
| Avaliar multi-tenancy | feita: ata de 2022-05-20, no prazo |
| Tempo por schema no log | feita: `d2bbdab`, 2022-04-20; SA:145 |
| Janela fora do horário comercial | processo; sem confirmação. A cópia de junho foi num sábado |
| Pausar o worker no deploy | sem evidência no repositório nem nos rastros |
| Alerta no Sentry | sem evidência |
| Modelo de comunicado | sem evidência |

## 4. Como o tenant é identificado

| Período | Painel | API | Jobs e comandos |
|---|---|---|---|
| 2019-05 a 2022-06 | `DefinirSchemaTenant`, pelo `tenant_id` do usuário (`7a4da6a`) | desde `e75f608` (2021-03-04): slug no login e header `X-Clinica`, no mesmo middleware | job com `tenantId`, trocando o schema (`2fb26b9`); comando percorre as clínicas |
| 2022-06-28 a 2022-07-12 | `IdentificarTenant` | `IdentificarTenantPorCabecalho`, header `X-Clinica` (`827b1b7`) | job só com `agendamentoId`; comando sem laço por clínica (`827b1b7`) |
| 2022-07-12 a 2022-11-08 | igual | slug só no login; depois, o dono do token (`9356b12`) | igual: o comando segue sem laço por clínica |
| desde 2022-11-08 | `IdentificarTenant` (`routes/web.php:21`) | igual (`app/Http/Controllers/Api/V1/AuthController.php:24-28`; `routes/api.php:11`) | job só com `agendamentoId`; o comando volta a percorrer as clínicas, para usar o fuso de cada uma (`81c9949`; hoje `app/Console/Commands/EnfileirarLembretes.php:21-29`) |

Pontos do HEAD para o HLD:

- `app/Tenancy/TenantScope.php:15`: sem contexto ativo, **não filtra**. O teste confirma: `Paciente::count()` retorna 2 com duas clínicas (`tests/Feature/Tenancy/IdentificarTenantTest.php:60`).
- O job busca o agendamento pelo id, sem definir contexto (`app/Jobs/EnviarLembreteAgendamento.php:30`).
- `users.tenant_id` é obrigatório e indexado, mas sem chave estrangeira (`database/migrations/2014_10_12_000000_create_users_table.php:18`).
- `withoutGlobalScopes` só aparece em teste. `DB::table` só aparece, em `app/`, no comando de criptografia, que percorre todas as clínicas.
- Listeners e comandos filtram `tenant_id` à mão (`app/Listeners/AvisarListaEspera.php:21`, `app/Console/Commands/RelatorioFaltas.php:33`).

**Não recomendo ADR própria:** no painel e nos jobs, a identificação faz parte da A3 e da A5. A troca do `X-Clinica` pelo token pertence à A5 e à decisão de autenticação da API (dossiê C).

## 5. Outras decisões do recorte que as hipóteses não citam

- **Fuso por clínica.** `3b304c1` (2019-05-06) criou `tenants.timezone`, com padrão America/Sao_Paulo. Sem discussão registrada. Passou a ser usado na API em `a00525b` (2022-03-15), no painel em `827b1b7` e nos lembretes em `81c9949`. Needs Input: por que existia desde 2019, com três clínicas parceiras. Descartado na seção 6.
- **Login da equipe fora do schema da clínica.** `users` ficou no `public`, com e-mail único no sistema inteiro (ARQ:25). Uma conta pertence a uma só clínica. Consequência da A3.
- **Unicidade por clínica.** Índice único `(tenant_id, email)` em pacientes (`08fab1a`) e CPF repetido barrado por consulta (`827b1b7`). A de CPF não tem índice único: `cpf_hash` tem só índice comum.
- **Papéis de usuário.** `admin`, `recepcao` e `profissional` existem desde `4cef92a`. No HEAD não restringem rotas; aparecem no cabeçalho e no model (`app/Models/User.php:40`). Dado para a seção de segurança do HLD.
- **`composer.lock` versionado só em 2023.** Ignorado desde `c5c258b`; versionado em `40d1dc9`, como avisado em SA:156. Sem motivo registrado.

## 6. Candidatos descartados

Critério: "Os 3 Es neste trabalho", em `execucao/PLANO.md`. Falta de motivo não reprova em "evidente".

| Candidato | Evidência | E que falha |
|---|---|---|
| php-cs-fixer, depois Pint | `d747518` (2019-04-25), `d179407` e `97ab0bf` (2023-01-10); SG:49-56 | **Estrutural:** só muda a formatação; `97ab0bf` tocou 120 arquivos sem mudar componente, dado ou integração |
| Upgrades de Laravel e PHP | `5f57d55` (6 / 7.4), `2069974` (8 / 8.0), `9cae2ef` (9 / 8.1), `40d1dc9` (10 / 8.2); SA:154-156 | **Estrutural:** novas versões da mesma escolha (A1), sem mudar fronteiras; sobre o Laravel 10, Rafael diz que para fora da API não mudou "nada, só dependência" (SA:156) |
| Upgrades de PostgreSQL | `ea99585` (13), `3962b4f` (15), `c83bd4a` (16), `989d7cc` (16.15) | **Estrutural:** novas versões da mesma escolha (A2); no repositório, só muda a tag da imagem de desenvolvimento |
| Melhorias no `tenants:migrate` | `6d40f5d`, `827eee1`, `d2bbdab` | **Estrutural:** detalhe de um comando da A3 (progresso, tolerância a falha, log) |
| Migrations em paralelo por schema | AT:23-27 | **Estável:** só houve protótipo; nunca vigorou. É alternativa da A5 |
| Row Level Security | AT:35-44 | **Estável:** rejeitada na reunião; nunca vigorou. É alternativa da A5 |
| Comando de cópia dos schemas | `f60eb60`, removido em `d7a7363` | **Estrutural:** ferramenta de execução única; a mudança de dados é a própria A5 |
| Regras de deploy pós-incidente | PM:81-87 | **Estrutural:** processo de operação, não muda componente nem dado |
| Hotfix dos lembretes 3h adiantados | `81c9949`; SG:25-42 | **Estrutural:** correção de bug. É consequência da A5 |
| Fuso por clínica | `3b304c1`, `a00525b`, `81c9949` | **Estrutural:** um atributo da clínica, sem mudar fronteira ou integração |
| Validação dos dígitos do CPF | `3c1ddda` (2022-02-15) | **Estrutural:** regra de formulário |
| App com GraphQL e microsserviço de agenda | ARQ:69-70 | **Estável:** plano de 2019, nunca implementado |

## 7. Alertas para as próximas etapas

1. `docs/ARQUITETURA.md` retrata julho de 2019 (última edição: `dd800dc`). Não serve como prova do presente.
2. Caminhos em `database/migrations/tenant/` e `app/Tenancy/GerenciadorSchemas.php` só existem no histórico. Podem ser citados, desde que como passado.
3. Datas de commit não são datas de deploy. Produção só aparece em AT:72, SA:147 e no postmortem.
4. Em 2019, a alternativa rejeitada chamava-se `clinica_id`; em 2022, a coluna adotada é `tenant_id`.
5. Três confirmações humanas para a etapa 2: `git show c5c258b:docker-compose.yml`, `git show 827b1b7 -- app/Jobs/EnviarLembreteAgendamento.php` e `git show d2bbdab:app/Console/Commands/TenantsMigrate.php` (ordenação por id).
