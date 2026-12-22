# Dossiê D: estado atual (HEAD `683762f`)

Base para `docs/HLD.md` e `docs/c4/`. Caminhos relativos à raiz do fork.

**Como ler.**
- `arquivo:linha` = provado no HEAD.
- **[rastro]** = só uma conversa, ata ou postmortem afirma; o código não prova.
- **[framework]** = comportamento padrão do Laravel ou de um pacote, não escrito no repositório. Conferido no código-fonte público das versões travadas em `composer.lock` (Laravel v10.50.3, `composer.lock:1271`; Sanctum v3.3.3, `composer.lock:1537`; flysystem-aws-s3-v3 3.35.3, `composer.lock:2002`), salvo quando dito o contrário.
- **[inferência]** = conclusão tirada do código, não executada.

**Limite.** A aplicação não foi executada: `vendor/` não existe no fork e nenhum contêiner foi subido. Schema, rotas e códigos HTTP vêm de leitura.

O último commit que tocou código ou configuração é `989d7cc` (2025-11-18). Os dois seguintes só trazem documentos.

---

## 0. O que mais importa para o HLD e o C4

1. São **7 serviços** no compose: nginx, app, worker, scheduler, postgres, redis, s3 (`docker-compose.yml:10-76`).
2. O S3 de desenvolvimento é **adobe/s3mock**, não minio (`docker-compose.yml:72`).
3. Canais de lembrete: **WhatsApp** para quem aceitou e **SMS** em dois casos: paciente que não aceitou WhatsApp e reserva quando o envio por WhatsApp falha (`config/lembretes.php:7`; `app/Lembretes/CanalComFallback.php:36-53`). E-mail não é canal.
4. `TrustProxies` **não confia em proxy nenhum** (`app/Http/Middleware/TrustProxies.php:15`). O valor `'*'`, posto em `69b2887` para o balanceador, foi perdido no upgrade para Laravel 10 (`40d1dc9`, 2023-07-11). Nenhum rastro comenta.
5. O isolamento entre clínicas é **só da aplicação** e não atua sem contexto ativo (`app/Tenancy/TenantScope.php:15`).
6. Os papéis admin, recepção e profissional **existem e não restringem nada** (seção 7.1).
7. Vários registros **não têm caminho de criação na aplicação**: clínicas, usuários, profissionais, serviços, disponibilidades, bloqueios e entradas da lista de espera só são criados no seed (seção 10.2). Como a produção os cria é **Needs Input** (seção 10.3).
8. RDS, ElastiCache, balanceador e duas instâncias são **[rastro]**. A última descrição do conjunto é de abril de 2022 (seção 9).

---

## 1. Contexto: pessoas e sistemas externos

### Pessoas

| Pessoa | Como usa | Evidência |
|---|---|---|
| Equipe da clínica: recepção, profissional, admin | Painel web, login por e-mail e senha, com opção "Manter conectado" | `app/Models/User.php:14-18`; `routes/web.php:14-40`; `app/Http/Controllers/Auth/LoginController.php:26`; `resources/views/auth/login.blade.php:19` |
| Paciente | App consome `/api/v1`; também recebe o lembrete por WhatsApp ou SMS | `routes/api.php:8-17`; `app/Http/Controllers/Api/V1/AuthController.php:30-36`; `app/Jobs/EnviarLembreteAgendamento.php:36` |

Os três papéis têm acesso idêntico. No C1, uma única pessoa "Equipe da clínica" é o retrato mais fiel. Os comandos artisan (seção 6.3) são tarefa operacional, não uma pessoa do C1.

### Sistemas externos

| Sistema | Papel | Protocolo | Evidência |
|---|---|---|---|
| App do paciente | Cliente da API; fora do repositório | HTTP/JSON, token Bearer | `routes/api.php:8-17`; o repositório não tem código do app |
| WhatsApp Cloud API (Meta) | Canal principal | HTTPS POST a graph.facebook.com, versão v18.0 por padrão, timeout 10 s | `app/Lembretes/Canais/WhatsAppCloud.php:26-51`; `config/lembretes.php:11` |
| Twilio | SMS: canal de quem não aceitou WhatsApp e reserva quando o WhatsApp falha | HTTPS POST a api.twilio.com, Basic Auth, timeout 10 s | `app/Lembretes/Canais/SmsTwilio.php:28-36` |
| Sentry | Exceções não tratadas | SDK sentry-laravel 4.29.0 | `app/Exceptions/Handler.php:27-29`; `config/sentry.php:11`; `composer.lock:3741` |
| Amazon S3 | Guarda os anexos. O uso em produção é **[rastro]** (seção 9); o código só prova o disco `s3` | API S3 sobre HTTPS | `config/filesystems.php:47-58`; `app/Anexos/ArmazenamentoAnexos.php:14` |

**Decisão para os diagramas.** O C1 mostra o **Amazon S3** como sistema externo. O C2 mostra um container de **armazenamento de anexos**, com nota: no `docker-compose.yml` ele é o s3mock (`docker-compose.yml:71-76`); em produção, o Amazon S3 **[rastro]**.

Ressalvas:
- No `.env.example`, WhatsApp e SMS estão com driver `log` e o DSN do Sentry está vazio (`.env.example:45`, `:50`, `:55`). Subindo o compose como está, nenhum dos três é chamado.
- Não há webhook de retorno do WhatsApp nem do Twilio: nenhuma rota os recebe (`routes/api.php:8-17`, `routes/web.php:12-40`).
- SMTP não é sistema externo atual (seção 10.1).
- A tecnologia do app é desconhecida. O React Native de `docs/ARQUITETURA.md:69` é plano de 2019. **Needs Input.**

---

## 2. Containers

### 2.1 Inventário

| Container | Imagem | Comando | Responsabilidade | Porta no host | Evidência |
|---|---|---|---|---|---|
| nginx | nginx:1.27.5-alpine | padrão da imagem | Estáticos de `public/`, FastCGI, gzip, limite de 20 MB | 8080→80 | `docker-compose.yml:11-19`; `docker/nginx/default.conf:1-29` |
| app | horalis-app:dev, de php:8.2.34-fpm-bookworm | php-fpm | Painel e API. Na subida: espera o banco, migra e roda o seed | nenhuma | `docker-compose.yml:21-38`; `docker/Dockerfile:3`, `:25-26`; `docker/entrypoint.sh:4-16` |
| worker | mesma imagem | `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | Executa os jobs e envia lembretes | nenhuma | `docker-compose.yml:40-42` |
| scheduler | mesma imagem | `php artisan schedule:work` | A cada 10 min, enfileira lembretes | nenhuma | `docker-compose.yml:44-46`; `app/Console/Kernel.php:15` |
| postgres | postgres:16.15-alpine | padrão | Banco relacional, volume `postgres-data` | nenhuma | `docker-compose.yml:48-61` |
| redis | redis:7.2.16-alpine | padrão | Fila, sessões, travas e contadores do rate limit | nenhuma | `docker-compose.yml:63-69` |
| s3 (armazenamento de anexos) | adobe/s3mock:4.7.0 | padrão | Faz o papel do Amazon S3 em desenvolvimento, bucket `horalis-anexos` | 9090→9090 | `docker-compose.yml:71-76` |

Detalhes:
- `app`, `worker` e `scheduler` compartilham imagem e `.env` (`docker-compose.yml:1-8`). O HLD deve apresentá-los como **um código, três processos**.
- `worker` e `scheduler` só sobem com o `app` saudável (`docker-compose.yml:6-8`), isto é, com `/tmp/horalis-pronto` criado após migrate e seed (`docker-compose.yml:35`; `docker/entrypoint.sh:15`).
- O volume do compose persiste só o Postgres (`docker-compose.yml:78-79`). Redis e s3 não têm volume.
- Nenhum serviço declara `restart` (`docker-compose.yml:1-79`).
- O nginx escuta só HTTP (`docker/nginx/default.conf:2`).
- A imagem instala dependências de desenvolvimento: não há `--no-dev` (`docker/Dockerfile:16`).
- O compose é o ambiente **de desenvolvimento**: imagem `horalis-app:dev` (`docker-compose.yml:2`), senha fixa do banco (`docker-compose.yml:51-53`) e S3 simulado (`docker-compose.yml:72`). Não há manifesto de produção nem pipeline no repositório.

### 2.2 Relações

| Origem | Destino | Propósito | Protocolo | Evidência |
|---|---|---|---|---|
| Navegador da equipe | nginx | Painel | HTTP 8080 (dev) | `docker-compose.yml:13-14` |
| App do paciente | nginx | API v1 | HTTP/JSON 8080 (dev) | `routes/api.php:8`; `app/Providers/RouteServiceProvider.php:32-34` |
| nginx | app | Executar PHP | FastCGI 9000 | `docker/nginx/default.conf:21` |
| app | postgres | Leitura e escrita | PostgreSQL/TCP 5432 | `.env.example:11-13`; `config/database.php:66-79` |
| app | redis | Sessão e contadores do rate limit | Redis (RESP)/TCP 6379, cliente predis | `.env.example:19-28`; `config/database.php:124` |
| app | s3 | **Só gravar** o anexo | API S3 sobre HTTP 9090 (dev) | `app/Anexos/ArmazenamentoAnexos.php:28`; `.env.example:38` |
| Navegador da equipe | s3 | Baixar por URL pré-assinada, **sem passar pela aplicação** | HTTP 9090 (dev) | `app/Http/Controllers/AnexoController.php:30`; `.env.example:39` |
| scheduler | postgres | Buscar clínicas e agendamentos | PostgreSQL/TCP 5432 | `app/Console/Commands/EnfileirarLembretes.php:21-31` |
| scheduler | redis | Travas e publicação de jobs | Redis/TCP 6379 | `app/Console/Commands/EnfileirarLembretes.php:33-34`; `app/Console/Kernel.php:15` |
| worker | redis | Consumir filas | Redis/TCP 6379 | `docker-compose.yml:42` |
| worker | postgres | Ler agendamento, gravar envio, registrar falha | PostgreSQL/TCP 5432 | `app/Jobs/EnviarLembreteAgendamento.php:30`, `:38`; `config/queue.php:103-107` |
| worker | WhatsApp Cloud API | Enviar lembrete | HTTPS/JSON | `app/Lembretes/Canais/WhatsAppCloud.php:26-51` |
| worker | Twilio | Enviar SMS | HTTPS, formulário | `app/Lembretes/Canais/SmsTwilio.php:28-36` |
| app, worker, scheduler | Sentry | Exceções | HTTPS, se houver DSN | `app/Exceptions/Handler.php:27-29` |

`worker` e `scheduler` não acessam o S3: `ArmazenamentoAnexos` só é usado em `app/Http/Controllers/AnexoController.php:13` e `:26`.

A relação app → s3 é só de gravação. A URL temporária é assinada localmente, com a chave secreta, sem chamar o S3 [framework]; o arquivo vai do s3 ao navegador.

### 2.3 Usos do Redis

| Uso | Banco | Evidência |
|---|---|---|
| Filas `notificacoes` e `default` | 0 | `config/queue.php:65-72`; `config/database.php:131-138` |
| Marca `lembretes:enfileirado:{id}`, 1 h | 1 | `app/Console/Commands/EnfileirarLembretes.php:33`; `config/cache.php:77-79`; `config/database.php:140-147` |
| Trava do `withoutOverlapping` | 0 [framework] | `app/Console/Kernel.php:15`; `config/cache.php:80` |
| Sessões do painel | 0 [framework] | `config/session.php:21`, `:75` |
| Contadores do rate limit | 1, pelo store de cache padrão [framework] | `app/Providers/RouteServiceProvider.php:27-29` |

**A aplicação não guarda dados de negócio em cache.** A única chamada a `Cache` em `app/` é a marca do lembrete; consultas e telas vão sempre ao banco. No HLD, descreva o Redis como fila, sessão, travas e contadores, não como cache de leitura.

Nenhum código despacha para a fila `default`: o único job usa `notificacoes` (`app/Jobs/EnviarLembreteAgendamento.php:25`).

---

## 3. Componentes do container da aplicação

| Componente | Responsabilidade | Depende de | Evidência |
|---|---|---|---|
| Controllers do painel | Agenda, agendamentos, anexos, pacientes, profissionais, lista de espera, login; devolvem Blade | Models, Disponibilidade, ArmazenamentoAnexos, HashCpf, TenantContext | `app/Http/Controllers/`; `routes/web.php:12-40` |
| Controllers da API v1 | Token, horários, agendamentos | Models, Disponibilidade, TenantContext, AgendamentoResource | `app/Http/Controllers/Api/V1/`; `routes/api.php:8-17` |
| Autenticação | Sessão (`web`, `User`) e token opaco (Sanctum, `Paciente`) | Redis, PostgreSQL | `config/auth.php:40-45`; `config/sanctum.php:39`; `app/Models/Paciente.php:13` |
| IdentificarTenant | Lê `tenant_id` do usuário ou paciente e define a clínica; 401 sem usuário, 403 sem clínica | Tenant, TenantContext | `app/Http/Middleware/IdentificarTenant.php:15-28` |
| Tenancy | `TenantContext` (singleton), `TenantScope` (filtro), `BelongsToTenant` (filtro e preenchimento) | Tenant | `app/Tenancy/TenantContext.php:7-35`; `app/Tenancy/TenantScope.php:11-18`; `app/Tenancy/BelongsToTenant.php:11-22`; `app/Providers/AppServiceProvider.php:17` |
| Disponibilidade | Horários livres, conflito, feriados e bloqueios | Agendamento, Bloqueio, Profissional, `config/feriados.php` | `app/Agenda/Disponibilidade.php:17`, `:62`, `:73` |
| ArmazenamentoAnexos | Grava no S3; assina localmente a URL de 10 min | Disco `s3`, Anexo | `app/Anexos/ArmazenamentoAnexos.php:14-58` |
| Criptografia | Cast `encrypted` e HMAC do CPF | `APP_KEY`, `CPF_HASH_KEY` | `app/Criptografia/HashCpf.php:7-16`; `app/Models/Paciente.php:35-49`; `app/Models/Agendamento.php:52` |
| Eventos de status | `AgendamentoStatusAlterado` → `RegistrarMudancaDeStatus` e `AvisarListaEspera`, síncronos | Agendamento, ListaEspera, Log | `app/Models/Agendamento.php:86`; `app/Providers/EventServiceProvider.php:24-27` |
| EnfileirarLembretes | Seleciona agendamentos e despacha jobs | Tenant, Agendamento, Cache, fila | `app/Console/Commands/EnfileirarLembretes.php:17-43` |
| EnviarLembreteAgendamento | Revalida, monta a mensagem, envia, marca | CanalLembrete, Agendamento | `app/Jobs/EnviarLembreteAgendamento.php:28-39` |
| Canais de lembrete | Interface, fábrica, fallback, WhatsApp, SMS e log | APIs externas | `app/Lembretes/CanalLembrete.php:7-14`; `app/Lembretes/FabricaDeCanais.php:12-34`; `app/Lembretes/CanalComFallback.php:32-60` |
| Models Eloquent | Persistência | PostgreSQL | `app/Models/` |
| Views Blade | Telas do painel e layout comum | Controllers do painel, `public/css/painel.css` | `resources/views/layouts/painel.blade.php:1-47` |
| AgendamentoResource | Contrato JSON do agendamento na API | Agendamento, Profissional, Servico | `app/Http/Resources/AgendamentoResource.php:10-30` |
| Regra Cpf | Valida os dígitos do CPF no cadastro | nenhum | `app/Rules/Cpf.php:8-41` |
| Telefone | Normaliza para E.164 | usado pelos dois canais | `app/Lembretes/Telefone.php:7-24` |
| RelatorioFaltas | Comando de faltas por profissional | Tenant, Agendamento | `app/Console/Commands/RelatorioFaltas.php:17-58` |
| CriptografarDadosPacientes | Comando de conversão de dados antigos | HashCpf, banco direto | `app/Console/Commands/CriptografarDadosPacientes.php:17-50` |
| Tratamento de exceções | Envia as não tratadas ao Sentry | Sentry | `app/Exceptions/Handler.php:25-30` |
| Kernels e providers | Middlewares, agenda de comandos, rotas, rate limit, injeção e eventos | todos os acima | `app/Http/Kernel.php:40-92`; `app/Console/Kernel.php:13-16`; `app/Providers/RouteServiceProvider.php:25-39` |

`CanalLembrete` é resolvido pela fábrica no contêiner de injeção (`app/Providers/AppServiceProvider.php:19`).

**Para o C3:** comando e job usam o mesmo código, mas rodam nos contêineres `scheduler` e `worker`. Se aparecerem no C3 do `app`, uma nota deve dizer isso.

---

## 4. Fluxos

### 4.1 Requisição do painel (`GET /agenda`)

1. O navegador chama o nginx, que entrega ao PHP-FPM (`docker/nginx/default.conf:13-24`).
2. Middlewares globais e grupo `web`: cookies, sessão, CSRF (`app/Http/Kernel.php:40-63`).
3. `auth` confere a sessão; sem login, redireciona a `/login` (`app/Http/Middleware/Authenticate.php:15`).
4. `tenant` define a clínica do usuário (`app/Http/Middleware/IdentificarTenant.php:21-25`).
5. O controller valida `data` e `profissional_id` e consulta; o escopo acrescenta `tenant_id` (`app/Http/Controllers/AgendaController.php:15-28`; `app/Tenancy/TenantScope.php:15-17`).
6. Responde a view (`app/Http/Controllers/AgendaController.php:30-36`).

**Criação pelo painel** (`app/Http/Controllers/AgendamentoController.php:29-72`): valida ids dentro da clínica, calcula o fim pela duração, recusa dia bloqueado e conflito, grava. **Não** confere a faixa de atendimento do profissional e **não** usa transação nem trava, ao contrário da API.

### 4.2 Requisição da API com token

**Obter o token** (`app/Http/Controllers/Api/V1/AuthController.php:15-46`):
1. `POST /api/v1/auth/token` com `email`, `senha`, `clinica` (slug) e `dispositivo` opcional.
2. Localiza a clínica pelo slug e ativa o contexto (`:24-28`).
3. Busca o paciente e confere a senha (`:30-34`). Falha: 422 com mensagem única.
4. Cria o token e responde 201 (`:36-45`).

**Usar o token** (`POST /api/v1/agendamentos`):
1. `auth:sanctum` identifica o paciente (`routes/api.php:11`).
2. `throttle:api` aplica 60 por minuto (`app/Http/Kernel.php:67`). Roda depois da autenticação pela ordem de prioridade [framework].
3. `tenant` define a clínica pelo **dono do token** (`app/Http/Middleware/IdentificarTenant.php:21`). Não existe mais cabeçalho `X-Clinica`.
4. O controller valida e resolve `reagendar_de` e o serviço (`app/Http/Controllers/Api/V1/AgendamentoController.php:35-49`).
5. Em transação, trava a linha do profissional com `lockForUpdate` (`:51-52`).
6. Conflito: 409 (`:54-56`). Fora da agenda: 422 (`:58-63`).
7. Cria, cancela o anterior se for reagendamento e responde 201 (`:65-79`).

### 4.3 Lembrete, do agendador ao envio

1. O `scheduler` roda `lembretes:enfileirar` a cada 10 min com `withoutOverlapping` (`app/Console/Kernel.php:15`).
2. Para cada clínica, calcula "agora" no fuso dela e soma 24 h (`app/Console/Commands/EnfileirarLembretes.php:21-23`; `app/Models/Tenant.php:25-28`; `config/lembretes.php:5`).
3. Busca os `agendado` ou `confirmado`, sem lembrete, na janela, com filtro **explícito** por `tenant_id` (`app/Console/Commands/EnfileirarLembretes.php:25-31`).
4. `Cache::add` por agendamento, com validade de 1 h, evita job repetido (`:33`).
5. Despacha para `notificacoes`. O payload leva **só** `agendamentoId` (`app/Jobs/EnviarLembreteAgendamento.php:23-26`).
6. O `worker` recarrega o agendamento **sem contexto de clínica** e desiste se não existir, não estiver ativo ou já tiver lembrete (`:30-34`).
7. Monta o texto com primeiro nome, clínica, data, hora, profissional e link de teleconsulta (`:41-57`).
8. `CanalComFallback` tenta o WhatsApp se `aceita_whatsapp` e houver telefone (`app/Lembretes/Canais/WhatsAppCloud.php:19-22`); sem aceite ou com erro, tenta SMS (`app/Lembretes/CanalComFallback.php:36-53`).
9. Sucesso: grava `lembrete_enviado_em` (`app/Jobs/EnviarLembreteAgendamento.php:38`).
10. Todos falham: lança `FalhaNoEnvioDoLembrete` (`app/Lembretes/CanalComFallback.php:55-59`) e o job volta à fila.

Tempos: job 30 s < worker 60 s < `retry_after` 90 s (`app/Jobs/EnviarLembreteAgendamento.php:19`; `docker-compose.yml:42`; `config/queue.php:69`). Dois canais de 10 s cabem nos 30 s.

**Estouro dos 30 s** [framework; inferência, não executada]: o Laravel não interrompe só o job. O alarme encerra o **processo do worker**, e o job, ainda reservado, volta pelo `retry_after` (90 s), não pelo backoff; na última tentativa, é marcado como falho. O compose não declara `restart` para o worker (`docker-compose.yml:40-42`), então o contêiner ficaria parado até alguém subi-lo. É diferente de um erro da API externa, que lança exceção e segue o backoff.

Detalhe: com `$tries = 3` há só duas esperas, 30 s e 120 s. O terceiro valor do backoff, 300 s, **nunca é usado** (`app/Jobs/EnviarLembreteAgendamento.php:17`, `:21`) [framework].

Esgotadas as tentativas, vai para `failed_jobs` (`config/queue.php:103-107`). Vencida a trava de 1 h, o agendador enfileira de novo enquanto estiver na janela [inferência].

### 4.4 Upload e download de anexo

**Upload** (`app/Http/Controllers/AnexoController.php:13-24`):
1. `POST /agendamentos/{id}/anexos`; busca o agendamento no escopo da clínica.
2. Valida: até 10 MB; pdf, jpg, jpeg, png ou txt (`:18`).
3. Grava no S3 em `tenants/{tenant}/agendamentos/{id}/{uuid}.{ext}` (`app/Anexos/ArmazenamentoAnexos.php:20-30`) e depois registra em `anexos` (`:32-38`).

**Download** (`app/Http/Controllers/AnexoController.php:26-31`):
1. `GET /anexos/{id}`; busca no escopo da clínica, 404 se for de outra.
2. Assina localmente uma URL de 10 min, sem chamar o S3 [framework] (`app/Anexos/ArmazenamentoAnexos.php:16`, `:41-47`) e redireciona.
3. O navegador baixa direto do S3.

Em desenvolvimento, a URL usa o endpoint público, porque o navegador não resolve o nome `s3` (`app/Anexos/ArmazenamentoAnexos.php:49-58`; `.env.example:38-39`). Não há rota para apagar anexo.

---

## 5. Modelo de dados final

Um único schema, `public` (`config/database.php:77`).

| Tabela | Colunas relevantes | Chaves e índices | `tenant_id` |
|---|---|---|---|
| `tenants` | nome, slug, timezone (padrão America/Sao_Paulo) | slug único | é a própria clínica |
| `users` | name, email, email_verified_at, password, papel (padrão `recepcao`), remember_token | email único **global**; índice em tenant_id | sim, NOT NULL, **sem FK** |
| `profissionais` | nome, especialidade, registro, email, ativo | índice em tenant_id | sim, **anulável**, FK |
| `servicos` | nome, duracao_minutos (padrão 30) | índice em tenant_id | sim, **anulável**, FK |
| `disponibilidades` | profissional_id, dia_semana, hora_inicio, hora_fim | FK profissional (cascade); índice em tenant_id | sim, **anulável**, FK |
| `bloqueios` | profissional_id (nulo = clínica toda), data, data_fim, motivo | FK profissional (cascade); índice em tenant_id | sim, **anulável**, FK |
| `pacientes` | nome, **cpf (cifrado)**, cpf_hash, telefone, email, data_nascimento, senha, remember_token, aceita_whatsapp (padrão false) | único (tenant_id, email); índice **não único** em cpf_hash; índice em tenant_id | sim, **anulável**, FK |
| `agendamentos` | paciente_id, profissional_id, servico_id, inicio, fim, status (padrão `agendado`), **notas_clinicas (cifrado)**, lembrete_enviado_em, link_teleconsulta, convenio | 3 FKs; índice (profissional_id, inicio); índice em convenio; índice em tenant_id | sim, **anulável**, FK |
| `anexos` | agendamento_id, caminho, nome_original, tipo, tamanho | FK agendamento (cascade); índice em tenant_id | sim, **anulável**, FK |
| `lista_espera` | paciente_id, profissional_id e servico_id anuláveis, data_desejada, observacao, avisado_em | FKs; índice (tenant_id, data_desejada) | sim, NOT NULL, FK |
| `personal_access_tokens` | tokenable (morphs), name, token, abilities, last_used_at, expires_at | token único | não |
| `failed_jobs` | uuid, connection, queue, payload, exception, failed_at | uuid único | não |
| `password_resets` | email, token | índice em email | não; **sem uso** |

Migrations de origem:

| Tabela | Arquivos em `database/migrations/` |
|---|---|
| `tenants` | `database/migrations/2019_05_06_140000_create_tenants_table.php:16-23`; `schema` removida em `database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php:11-13` |
| `users` | `database/migrations/2014_10_12_000000_create_users_table.php:16-26` |
| `profissionais`, `servicos` | `database/migrations/2019_04_10_103000_create_profissionais_table.php:16-24`; `database/migrations/2019_04_10_103100_create_servicos_table.php:16-21` |
| `disponibilidades` | `database/migrations/2019_04_12_164500_create_disponibilidades_table.php:16-25` |
| `bloqueios` | `database/migrations/2019_05_28_104000_create_bloqueios_table.php:16-24`; `database/migrations/2020_05_20_114000_add_data_fim_to_bloqueios_table.php:17` |
| `pacientes` | `database/migrations/2019_04_16_095000_create_pacientes_table.php:16-24`; `database/migrations/2021_03_04_111500_add_senha_to_pacientes_table.php:17-18`; `database/migrations/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php:10`; `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php:12`; `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php:12` |
| `agendamentos` | `database/migrations/2019_04_18_171000_create_agendamentos_table.php:16-31`; `database/migrations/2019_06_04_151000_add_lembrete_enviado_em_to_agendamentos_table.php:17`; `database/migrations/2020_03_24_101500_add_link_teleconsulta_to_agendamentos_table.php:17`; `database/migrations/2022_04_11_162000_add_convenio_to_agendamentos_table.php:12` |
| `anexos` | `database/migrations/2019_06_07_110000_create_anexos_table.php:16-26` |
| `tenant_id` com FK e índice em 7 tabelas, e único (tenant_id, email) | `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:9-30` |
| `lista_espera` | `database/migrations/2023_08_08_152000_create_lista_espera_table.php:11-22`; `database/migrations/2023_11_14_103000_add_avisado_em_to_lista_espera_table.php:12` |
| `personal_access_tokens` | `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php:16-24`; `database/migrations/2023_07_11_140500_add_expires_at_to_personal_access_tokens_table.php:12` |
| `failed_jobs` | `database/migrations/2019_08_19_000000_create_failed_jobs_table.php:16-23`; `database/migrations/2021_01_12_102000_add_uuid_to_failed_jobs_table.php:17` |
| `password_resets` | `database/migrations/2014_10_12_100000_create_password_resets_table.php:16-20` |

**Relações:** clínica 1:N com tudo. Paciente, profissional e serviço 1:N agendamentos. Agendamento 1:N anexos. Profissional 1:N disponibilidades e bloqueios. Lista de espera N:1 paciente e, opcionalmente, profissional e serviço.

**Proteção de campos**

| Campo | Técnica | Cast |
|---|---|---|
| `pacientes.cpf` | cifrado, AES-256-CBC (`config/app.php:131`) | `app/Models/Paciente.php:36` |
| `agendamentos.notas_clinicas` | cifrado | `app/Models/Agendamento.php:52` |
| `pacientes.cpf_hash` | HMAC-SHA256 com chave própria, calculado ao salvar | `app/Models/Paciente.php:44-48`; `app/Criptografia/HashCpf.php:15` |
| `pacientes.senha`, `users.password` | hash bcrypt | `app/Models/Paciente.php:38`; `app/Models/User.php:35`; `config/hashing.php:18` |

Em texto claro: nome, telefone, e-mail, nascimento, convênio e nome do arquivo anexado.

**Teleconsulta:** `link_teleconsulta` é uma URL digitada no formulário do painel (`resources/views/agendamentos/create.blade.php:43-44`; `app/Http/Controllers/AgendamentoController.php:39`). O sistema não cria sala nem se integra a provedor de vídeo; só exibe o link, devolve-o na API e o inclui no lembrete. Não é sistema externo do C1.

**Horários:** `inicio` e `fim` são `dateTime` sem fuso (`database/migrations/2019_04_18_171000_create_agendamentos_table.php:21-22`), gravados como hora local da clínica. A comparação usa `Tenant::agora()` (`app/Models/Tenant.php:25-28`). O fuso da aplicação é fixo em America/Sao_Paulo (`config/app.php:77`) e vale para os carimbos feitos com `now()`, como `lembrete_enviado_em` e `avisado_em`, mesmo que a clínica use outro fuso.

**Status:** `agendado`, `confirmado`, `cancelado`, `faltou`, `realizado` (`app/Models/Agendamento.php:15-31`), sem restrição no banco.

---

## 6. Interfaces públicas

### 6.1 Painel (grupo `web`, `app/Providers/RouteServiceProvider.php:36-37`)

| Método e rota | Middleware | Validação | Resposta | Rota em |
|---|---|---|---|---|
| GET `/health` | web | | 200 `{"status":"ok"}` | `routes/web.php:12` |
| GET `/login` | guest | | 200 | `routes/web.php:15` |
| POST `/login` | guest | email, password; `lembrar` lido como booleano, sem regra | 302 à agenda ou de volta com erro | `routes/web.php:16` |
| POST `/logout` | auth | | 302 a `/login` | `routes/web.php:19` |
| GET `/` | auth, tenant | | 302 a `/agenda` | `routes/web.php:22` |
| GET `/agenda` | auth, tenant | data Y-m-d, profissional_id inteiro; opcionais | 200 | `routes/web.php:24` |
| GET `/agendamentos/novo` | auth, tenant | nenhuma | 200 | `routes/web.php:26` |
| POST `/agendamentos` | auth, tenant | `app/Http/Controllers/AgendamentoController.php:33-42` | 302 | `routes/web.php:27` |
| PATCH `/agendamentos/{id}/status` | auth, tenant | status na lista | 302; 404 | `routes/web.php:28` |
| POST `/agendamentos/{id}/anexos` | auth, tenant | arquivo até 10 MB, 5 extensões | 302; 404 | `routes/web.php:30` |
| GET `/anexos/{id}` | auth, tenant | | 302 à URL assinada; 404 | `routes/web.php:31` |
| GET `/pacientes` | auth, tenant | `q` livre | 200, 20 por página | `routes/web.php:33` |
| GET `/pacientes/busca` | auth, tenant | cpf obrigatório | 302 à ficha ou à lista | `routes/web.php:34` |
| GET `/pacientes/{id}` | auth, tenant | | 200; 404 | `routes/web.php:35` |
| POST `/pacientes` | auth, tenant | `app/Http/Controllers/PacienteController.php:45-57` | 302 | `routes/web.php:36` |
| GET `/profissionais` | auth, tenant | | 200 | `routes/web.php:38` |
| GET `/lista-espera` | auth, tenant | | 200, sem paginação | `routes/web.php:39` |

Sem login: 302 a `/login`. Sem clínica: 403. CSRF inválido: 419 [framework].

**Erro de validação no painel:** 302 de volta à página anterior, com os erros e os campos preenchidos na sessão, exceto senhas [framework; `app/Exceptions/Handler.php:16-20`]. O layout mostra os erros no topo (`resources/views/layouts/painel.blade.php:36-42`). Dia bloqueado, conflito e CPF repetido seguem o mesmo padrão, com `back()->withErrors()` (`app/Http/Controllers/AgendamentoController.php:50`, `:54`; `app/Http/Controllers/PacienteController.php:56`).

**Rotas registradas por pacotes**, ausentes de `routes/` [framework]:
- `GET /sanctum/csrf-cookie`, do Sanctum, no grupo `web`. O repositório não a desliga (`config/sanctum.php:8-86`) e a cita no CORS (`config/cors.php:18`). Serve a SPAs com sessão, uso que não existe aqui: o middleware correspondente está comentado (`app/Http/Kernel.php:66`).
- Três rotas do Ignition, a página de erros de desenvolvimento, porque a imagem instala dependências de desenvolvimento (`composer.json:22`; `docker/Dockerfile:16`). Não entram nas interfaces públicas do produto.

### 6.2 API v1 (prefixo `/api/v1`)

| Método e rota | Auth | Validação | Respostas | Código |
|---|---|---|---|---|
| POST `/auth/token` | pública | email, senha, clinica; dispositivo até 100 | 201; 422; 429 | `app/Http/Controllers/Api/V1/AuthController.php:17-45` |
| GET `/horarios` | token | profissional_id, servico_id, data ≥ hoje na clínica | 200; 401; 403; 404; 422; 429 | `app/Http/Controllers/Api/V1/HorarioController.php:19-36` |
| GET `/agendamentos` | token | | 200, 20 por página; 401; 403; 429 | `app/Http/Controllers/Api/V1/AgendamentoController.php:20-29` |
| POST `/agendamentos` | token | profissional_id, servico_id, inicio `Y-m-d H:i`; convenio, reagendar_de opcionais | 201; 401; 403; 404; **409**; 422; 429 | `app/Http/Controllers/Api/V1/AgendamentoController.php:31-81` |
| DELETE `/agendamentos/{id}` | token | | 204; 401; 403; 404; 429 | `app/Http/Controllers/Api/V1/AgendamentoController.php:83-90` |

- Contrato de saída: `app/Http/Resources/AgendamentoResource.php:12-29`. Não expõe notas clínicas nem anexos.
- A API **não tem** rota para listar profissionais ou serviços, embora `/horarios` exija os ids. Como o app os obtém: **Needs Input.**
- **Não há** rota para revogar token.
- **Com** `Accept: application/json`, erro de validação responde 422 com `message` e `errors` [framework].
- **Sem** esse cabeçalho, a API responde como página: erro de validação vira 302 à URL anterior [framework], e falta de token vira 302 a `/login` (`app/Http/Middleware/Authenticate.php:15`). O 422 de credenciais inválidas, o 422 de horário fora da agenda e o 409 continuam em JSON, porque o controller os devolve diretamente (`app/Http/Controllers/Api/V1/AuthController.php:33`; `app/Http/Controllers/Api/V1/AgendamentoController.php:55`, `:62`).

### 6.3 Comandos artisan

| Comando | Uso | Agendado | Evidência |
|---|---|---|---|
| `lembretes:enfileirar` | Enfileira os lembretes | a cada 10 min | `app/Console/Commands/EnfileirarLembretes.php:13`; `app/Console/Kernel.php:15` |
| `relatorios:faltas {clinica} {--mes=}` | Faltas por profissional; padrão: mês anterior | não | `app/Console/Commands/RelatorioFaltas.php:13`, `:27-29` |
| `pacientes:criptografar` | Cifra dados antigos em texto claro | não | `app/Console/Commands/CriptografarDadosPacientes.php:13` |
| `inspire` | Resto do esqueleto do Laravel | não | `routes/console.php:17` |

---

## 7. Segurança, observabilidade e escalabilidade

### 7.1 Segurança

**Isolamento de tenant**
- Filtro global quando há contexto (`app/Tenancy/TenantScope.php:15-17`). Usado por 9 models: Agendamento, Anexo, Bloqueio, Disponibilidade, ListaEspera, Paciente, Profissional, Servico e User. `Tenant` não usa.
- **Sem contexto, não filtra e não falha.** O teste mostra 2 pacientes de 2 clínicas nessa condição (`tests/Feature/Tenancy/IdentificarTenantTest.php:60`).
- Fora do HTTP, ninguém define contexto. O código compensa com filtro explícito: `app/Console/Commands/EnfileirarLembretes.php:26`, `app/Console/Commands/RelatorioFaltas.php:33`, `app/Listeners/AvisarListaEspera.php:21`. O job busca por id.
- O banco não protege: não há RLS em nenhuma migration.
- Testes cobrem ficha, agenda, busca por CPF, status, anexo e cancelamento pela API (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php:16-97`). Não cobrem job, comandos, lista de espera, upload de anexo nem `POST /api/v1/agendamentos` com ids de outra clínica.

**Uso de `DB::table` e `withoutGlobalScopes`**

| Uso | Onde | Avaliação |
|---|---|---|
| `DB::table` em `app/` | só `app/Console/Commands/CriptografarDadosPacientes.php:22`, `:27`, `:35`, `:40` | percorre todas as clínicas de propósito |
| `DB::raw` | `app/Console/Commands/RelatorioFaltas.php:43-44` | consulta filtrada por tenant na linha 33 |
| `DB::transaction` | `app/Http/Controllers/Api/V1/AgendamentoController.php:51` | não fura o escopo |
| `Rule::exists` e `Rule::unique` | `app/Http/Controllers/AgendamentoController.php:34-36`; `app/Http/Controllers/PacienteController.php:49` | ignoram o escopo, mas filtram `tenant_id` à mão |
| `withoutGlobalScopes` | só em teste: `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php:96` | nenhum uso em `app/` |

**Autenticação e autorização**
- Painel: sessão de 120 min (`config/session.php:34`), regenerada no login (`app/Http/Controllers/Auth/LoginController.php:32`).
- "Manter conectado" envia o campo `lembrar` (`resources/views/auth/login.blade.php:19`), usado como segundo argumento de `Auth::attempt` (`app/Http/Controllers/Auth/LoginController.php:26`). Grava `users.remember_token` e um cookie de 576.000 min, cerca de 400 dias, que refaz o login depois que a sessão expira [framework].
- API: token opaco **sem expiração** (`config/sanctum.php:52`). Cada login cria outro e não apaga os anteriores (`app/Http/Controllers/Api/V1/AuthController.php:36`).
- **Sem autorização por papel:** nenhuma policy (`app/Providers/AuthServiceProvider.php:15-17`); `ehAdmin()` nunca é chamado (`app/Models/User.php:38`); `papel` só aparece no topo da tela (`resources/views/layouts/painel.blade.php:20`).

**Rate limiting**

| Alvo | Situação | Evidência |
|---|---|---|
| API | 60/min por id do usuário ou por IP | `app/Providers/RouteServiceProvider.php:27-29`; `app/Http/Kernel.php:67` |
| `/auth/token` | mesmo limite geral, por IP | `routes/api.php:9` |
| `/login` do painel | **nenhum** | `routes/web.php:16`; `app/Http/Kernel.php:56-63` |

**Outros**
- CORS da API aberto a qualquer origem, sem credenciais (`config/cors.php:22`, `:32`).
- Cookie de sessão HttpOnly e SameSite=lax (`config/session.php:184`, `:199`); `secure` depende do ambiente e não está no `.env.example` (`config/session.php:171`).
- `.env` fora da imagem (`.dockerignore:2`), montado só leitura (`docker-compose.yml:5`).
- `APP_KEY` e `CPF_HASH_KEY` do `.env.example` são de desenvolvimento e públicas (`.env.example:3`, `:42-43`).

### 7.2 Observabilidade

| Item | O que existe | O que falta |
|---|---|---|
| Health check | `GET /health` responde valor fixo (`routes/web.php:12`) | Não testa banco nem fila. Por estar no grupo `web`, abre sessão e depende do Redis de forma indireta [framework, inferência] |
| Saúde dos contêineres | app, postgres, redis (`docker-compose.yml:34-38`, `:57-61`, `:65-69`) | nginx, worker, scheduler e s3 sem verificação. A do `app` só vê o arquivo criado na subida, não o PHP-FPM |
| Log | stderr no `.env.example` (`.env.example:7`; `config/logging.php:97-106`); padrão do código é `stack`→arquivo (`config/logging.php:21`, `:55-59`) | Sem formato estruturado definido nem id de correlação |
| Log de negócio | mudança de status, lista de espera, falha de canal (`app/Listeners/RegistrarMudancaDeStatus.php:12`; `app/Listeners/AvisarListaEspera.php:34`; `app/Lembretes/CanalComFallback.php:48`) | Envio real com sucesso **não gera log**; só o driver `log` escreve (`app/Lembretes/Canais/LogCanal.php:25`) |
| Erros | Sentry (`app/Exceptions/Handler.php:27-29`), sem PII padrão (`config/sentry.php:54`) | Tracing em 0 no exemplo (`.env.example:56`). Alertas não estão no repositório |
| Filas | `failed_jobs` (`config/queue.php:103-107`) | Sem painel nem alerta de fila |
| Métricas | nenhuma própria da aplicação | |

### 7.3 Escalabilidade

**Favorece mais de uma instância**
- Sessão no Redis (`config/session.php:21`; `.env.example:22`), anexos no S3 (`app/Anexos/ArmazenamentoAnexos.php:14`), travas e contadores no Redis (`.env.example:19`).
- Envio de lembrete fora da requisição e em processo próprio (`docker-compose.yml:40-42`).
- Migration roda uma vez para todas as clínicas (`docker/entrypoint.sh:12`).

**Limita**
- `/agendamentos/novo` carrega **todos** os pacientes num select (`app/Http/Controllers/AgendamentoController.php:23`; `resources/views/agendamentos/create.blade.php:12-16`). A maior clínica tinha "uns 30 mil pacientes" **[rastro]** (`contexto/slack/geral.md:78`, 2023-06-06).
- Busca por nome com `ilike '%termo%'` e sem índice próprio (`app/Http/Controllers/PacienteController.php:18`).
- `whereDate('inicio', …)` aplica função à coluna; não há índice (tenant_id, inicio) (`app/Http/Controllers/AgendaController.php:25`).
- O enfileirador faz uma consulta por clínica a cada 10 min (`app/Console/Commands/EnfileirarLembretes.php:21-31`). Eram 900 clínicas ativas **[rastro]** (`contexto/slack/geral.md:125`, 2025-02-03).
- Um único worker declarado, com um job por vez (`docker-compose.yml:40-42`).
- O agendamento não usa `onOneServer` (`app/Console/Kernel.php:15`).

---

## 8. Riscos

Leitura nossa, para a seção de riscos do HLD. **Não usar em ADR.**

### Alta atenção

| # | Risco | Onde se vê |
|---|---|---|
| R1 | **Proxy não confiável.** Atrás de um balanceador, `ip()` seria o do proxy: clientes sem token dividiriam o mesmo limite de 60/min em `/auth/token`, e o Laravel não reconheceria o HTTPS terminado no balanceador. Era `'*'` desde `69b2887` e sumiu em `40d1dc9` | `app/Http/Middleware/TrustProxies.php:15`; `app/Providers/RouteServiceProvider.php:28` |
| R2 | **Isolamento falha aberto.** Código novo em comando ou job que esqueça o filtro lê todas as clínicas em silêncio | `app/Tenancy/TenantScope.php:15` |
| R3 | **Sem autorização por papel.** Qualquer login da clínica vê CPF e notas clínicas | `resources/views/pacientes/show.blade.php:13`, `:43`; `app/Providers/AuthServiceProvider.php:15-17` |
| R4 | **Lembrete marcado sem envio.** O driver padrão é `log`; se a variável faltar em produção, o job escreve no log e grava `lembrete_enviado_em` | `config/lembretes.php:10`, `:18`; `app/Lembretes/FabricaDeCanais.php:29`; `app/Jobs/EnviarLembreteAgendamento.php:36-38` |
| R5 | **Agendamento duplo pelo painel.** Verifica e grava sem transação nem trava; o banco não tem restrição de sobreposição. A trava da API não protege contra o painel | `app/Http/Controllers/AgendamentoController.php:53-57`; `database/migrations/2019_04_18_171000_create_agendamentos_table.php:27-30` |
| R6 | **Login do painel sem limite de tentativas** | `routes/web.php:16`; `app/Http/Controllers/Auth/LoginController.php:26` |
| R7 | **Token sem expiração e sem revogação na aplicação.** Celular perdido exige apagar a linha à mão | `config/sanctum.php:52`; `routes/api.php:8-17` |

### Média atenção

| # | Risco | Onde se vê |
|---|---|---|
| R8 | **Feriados móveis param em 2020.** Carnaval, Sexta-feira Santa e Corpus Christi ficam abertos desde 2021 | `config/feriados.php:16-23` |
| R9 | **Telefone sem DDD recebe 11.** Fora de São Paulo, o lembrete pode ir a outra pessoa | `app/Lembretes/Telefone.php:7`, `:15-17` |
| R10 | **Entrega "ao menos uma vez".** Falha entre envio e gravação, ou timeout após o aceite, repete a mensagem | `app/Jobs/EnviarLembreteAgendamento.php:36-38`; `app/Lembretes/CanalComFallback.php:41-52` |
| R11 | **Fallback só cobre erro da chamada HTTP.** WhatsApp aceito e não entregue não gera SMS, por falta de webhook | `app/Lembretes/Canais/WhatsAppCloud.php:51`; `routes/api.php:8-17` |
| R12 | **Lista de espera promete mais do que faz.** Marca `avisado_em` e loga; ninguém recebe mensagem, e a tela mostra "Avisado" | `app/Listeners/AvisarListaEspera.php:31-38`; `resources/views/lista-espera/index.blade.php:17`, `:29` |
| R13 | **Paciente cancela em qualquer status**, até `realizado` ou `faltou`, o que altera o relatório de faltas | `app/Http/Controllers/Api/V1/AgendamentoController.php:85-87`; `app/Console/Commands/RelatorioFaltas.php:34` |
| R14 | **Reativar cancelado não confere conflito** | `app/Http/Controllers/AgendamentoController.php:82`; `app/Models/Agendamento.php:75-87` |
| R15 | **Trocar `APP_KEY` torna CPF e notas ilegíveis.** Rodar `pacientes:criptografar` depois cifraria o texto já cifrado e trocaria o hash | `app/Console/Commands/CriptografarDadosPacientes.php:52-61`, `:27-30` |
| R16 | **`CPF_HASH_KEY` ausente não gera erro**: o HMAC usa chave vazia | `app/Criptografia/HashCpf.php:15`; `config/app.php:133` |
| R17 | **`tenant_id` anulável em 7 tabelas** e `users.tenant_id` sem FK | `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php:23`; `database/migrations/2014_10_12_000000_create_users_table.php:18` |
| R18 | **CPF repetido sob concorrência**: checagem na aplicação, índice não único | `app/Http/Controllers/PacienteController.php:55`; `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php:12` |
| R19 | **Redis acumula sessão, fila, travas e contadores**; no compose, sem volume nem senha | `docker-compose.yml:63-69`; `.env.example:27` |
| R20 | **Log ambíguo.** `usuario_id` guarda id de `users` no painel e de `pacientes` na API | `app/Listeners/RegistrarMudancaDeStatus.php:17`; `routes/api.php:11` |
| R26 | **Estouro do timeout do job derruba o worker.** O processo termina e, sem `restart`, nada no compose o religa: os lembretes param. Inferência a partir do framework, não executada | `app/Jobs/EnviarLembreteAgendamento.php:19`; `docker-compose.yml:40-42` |

### Baixa atenção

| # | Risco | Onde se vê |
|---|---|---|
| R21 | O driver `log` grava telefone e texto do lembrete | `app/Lembretes/Canais/LogCanal.php:25-29` |
| R22 | Objeto órfão no S3 se a gravação no banco falhar | `app/Anexos/ArmazenamentoAnexos.php:28-38` |
| R23 | Quem tiver a URL assinada baixa o anexo por até 10 min | `app/Anexos/ArmazenamentoAnexos.php:16` |
| R24 | O entrypoint roda migrate e seed em toda subida. Num banco vazio, criaria clínicas de demonstração com senha `password`. Se produção usa essa imagem: **Needs Input** | `docker/entrypoint.sh:12-13`; `database/seeders/DatabaseSeeder.php:12-16`; `database/seeders/ClinicaBemEstarSeeder.php:27` |
| R25 | O painel aceita agendar no passado, fora da faixa de atendimento e com profissional inativo | `app/Http/Controllers/AgendamentoController.php:33-55` |

---

## 9. O que só os rastros dizem sobre a produção

| Afirmação | Data do fato | Data da mensagem | Fonte |
|---|---|---|---|
| Migração para a AWS concluída ("terminou na sexta"): "RDS, ElastiCache, aplicação e worker rodando lá" | 2021-06-04 | 2021-06-07 | `contexto/slack/arquitetura.md:105` |
| Segunda instância "atrás do balanceador" sobe ("subi ontem no fim do dia") | 2021-08-09 | 2021-08-10 | `contexto/slack/arquitetura.md:113` |
| Segunda instância retirada | 2021-08-10 | 2021-08-10 | `contexto/slack/arquitetura.md:120` |
| Bucket com bloqueio público e criptografia, e role "só com put/get": **planejados** | plano | 2021-08-10 | `contexto/slack/arquitetura.md:123` |
| "bucket e role **prontos** em produção" | até 2021-08-12 | 2021-08-12 | `contexto/slack/arquitetura.md:127` |
| "uns 41 mil arquivos" copiados; "duas instâncias de volta no balanceador" | até 2021-08-18 | 2021-08-18 | `contexto/slack/arquitetura.md:131` |
| RDS com uma instância; duas instâncias da aplicação; um contêiner de worker; ElastiCache para fila e sessões; Sentry | 2022-04-12 | 2022-04-14 | `docs/postmortems/2022-04-12-deploy-travado.md:27-31` |
| Deploy por pipeline: troca o código, migra, reinicia o worker | 2022-04-12 | 2022-04-14 | `docs/postmortems/2022-04-12-deploy-travado.md:32` |
| Criptografia de disco ativa no banco da AWS | não informada | 2022-05-03 | `contexto/emails/2022-05-03-dpo-criptografia.md:20` |
| Limite de conexões do RDS "já é uma preocupação hoje" | 2022-05-20 | 2022-05-20 | `contexto/atas/2022-05-20-reuniao-tenancy.md:33` |
| Existe staging | 2022-09-14 e 2023-07-05 | as mesmas | `contexto/slack/arquitetura.md:149`, `:154` |
| WhatsApp é o canal principal em todas as clínicas; SMS sai "sem aceite, ou se a mensagem falhar" | 2023-09-12 | 2023-09-12 | `contexto/slack/geral.md:85-86` |
| Custo de infraestrutura caiu após a unificação | "desde o ano passado" | 2023-10-17 | `contexto/slack/geral.md:103-104` |
| Atualização do RDS **agendada** "pra quinta 22h", ~10 min fora do ar; versão não citada, execução não confirmada | 2024-02-08 (previsto) | 2024-02-07 | `contexto/slack/arquitetura.md:159` |
| Twilio instável em produção; job preso e lembretes repetidos | 2024-03-11 | 2024-03-12 | `contexto/slack/arquitetura.md:162` |
| Worker estava no timeout padrão de 60 s; passa a `--tries=3 --timeout=60` | 2024-03-12 | 2024-03-12 | `contexto/slack/arquitetura.md:163`, `:165` |
| `retry_after` da conexão Redis "já tá em 90" | 2024-03-12 | 2024-03-12 | `contexto/slack/arquitetura.md:166-167` |
| Ajuste no ar, "nenhum job preso desde ontem" | até 2024-03-13 | 2024-03-13 | `contexto/slack/arquitetura.md:169` |
| "900 clínicas ativas" | 2025-02-03 | 2025-02-03 | `contexto/slack/geral.md:125` |

**Atualidade.** A última descrição do conjunto é de abril de 2022. Depois dela reaparecem o RDS (fevereiro de 2024) e o worker, o Twilio e uma conexão Redis (março de 2024). **Não** reaparecem o balanceador, o número de instâncias, o ElastiCache pelo nome nem o S3.

**Texto sugerido para o HLD:** "Em abril de 2022, segundo o postmortem daquele mês, a produção rodava na AWS, com RDS, ElastiCache e duas instâncias da aplicação atrás de um balanceador. O RDS volta a ser citado em fevereiro de 2024. Para o balanceador, o número de instâncias e o ElastiCache não há fonte posterior a 2022. O repositório não contém a infraestrutura de produção."

O que o código oferece de indício, sem provar: o cabeçalho `HEADER_X_FORWARDED_AWS_ELB` (`app/Http/Middleware/TrustProxies.php:27`, que é padrão do esqueleto do Laravel) e o disco `s3` (`config/filesystems.php:47-58`).

**Needs Input sobre a produção:** número atual de instâncias; tipo de balanceador e onde termina o TLS; versões de PostgreSQL e Redis; se usa a imagem do `docker/Dockerfile`; quantos workers; onde o scheduler roda; retenção de logs; backup e restauração; onde ficam as chaves; se `TrustProxies` é compensado fora do código.

---

## 10. O que parece existir, mas não existe ou não é usado

### 10.1 Deixou de existir

| Item | Situação | Prova |
|---|---|---|
| Schema por clínica, `DefinirSchemaTenant`, `GerenciadorSchemas`, `tenants:migrate`, `tenants:criar` | Removidos | `827b1b7` (2022-06-28) |
| Cabeçalho `X-Clinica` | Removido | `9356b12` (2022-07-12) |
| `tenantId` no payload do job | Existia e foi removido | `827b1b7` |
| `anexos:migrar-para-s3` e comando de unificação dos schemas | Removidos | `d7a7363` (2022-08-09) |
| Anexos em disco local (storage/app/anexos) | Substituídos pelo S3 | `1eec607` (2021-08-11); disco removido em `d7a7363` |
| Sessão em arquivo | Substituída pelo Redis | `4e96d46` (2021-08-17) |
| VPS, `scripts/deploy.sh`, `scripts/crontab`, supervisor | Removidos | `cad4e26` (2021-06-08) |
| Canal de e-mail | Classe removida; já não era selecionável pela configuração desde `16d93d2` (2023-09-12) | `5b4aca3` (2023-12-05) |
| mailhog | Removido do compose | `9ca4b39` (2024-06-11) |
| Scout e Meilisearch | Revertidos | `a9de541`, `307e564`, `c99efbb` (2023-06-06) |
| minio | Trocado pelo s3mock | `23ac85a` (2025-07-08) |
| `TrustProxies = '*'` | Perdido no upgrade | `40d1dc9` (2023-07-11) |

`docs/ARQUITETURA.md` retrata julho de 2019 (`docs/ARQUITETURA.md:3`). Continuam válidos nele, conferidos no código: monólito Laravel com Blade, sem build de JavaScript, e fim calculado pela duração do serviço. **Nunca existiram:** API GraphQL e microsserviço de agenda (`docs/ARQUITETURA.md:69-70`).

### 10.2 Existe sem uso ou incompleto

| Item | Situação | Evidência |
|---|---|---|
| Criação de clínica, usuário, profissional, serviço, disponibilidade, bloqueio e entrada na lista de espera | **Nenhuma rota nem comando**; em `app/` não há criação desses models, só nos seeds | `routes/web.php:12-40`; `routes/api.php:8-17`; `database/seeders/ClinicaBemEstarSeeder.php:21-104` |
| Edição de paciente | Não há rota. Aceite de WhatsApp, senha do app e telefone só entram no cadastro | `routes/web.php:33-36` |
| Edição de notas clínicas | Só na criação do agendamento | `app/Http/Controllers/AgendamentoController.php:66` |
| Papéis de usuário | Gravados, sem efeito | `app/Models/User.php:14-18`, `:38` |
| Redefinição de senha | Sem rota. A config aponta para `password_reset_tokens`, e a tabela criada é `password_resets` | `config/auth.php:98`; `database/migrations/2014_10_12_100000_create_password_resets_table.php:16` |
| Verificação de e-mail | Listener padrão; o evento nunca é disparado | `app/Providers/EventServiceProvider.php:21-23` |
| E-mail em geral | `MAIL_*` e `config/mail.php` presentes; nada envia | `.env.example:30-32` |
| Broadcasting | Provider comentado; `routes/channels.php` não é carregado | `config/app.php:174` |
| `TrustHosts` | Comentado | `app/Http/Kernel.php:41` |
| `TenantContext::limpar()` | Nunca chamado | `app/Tenancy/TenantContext.php:16` |
| `expires_at` do token | Coluna existe; nada preenche | `database/migrations/2023_07_11_140500_add_expires_at_to_personal_access_tokens_table.php:12` |
| Fila `default` | Consumida, nunca alimentada | `docker-compose.yml:42` |
| `pacientes:criptografar` | Conversão de 2022, ainda disponível | `app/Console/Commands/CriptografarDadosPacientes.php:13` |
| `search_path` | Só o valor fixo `public`, padrão do Laravel; não é o mecanismo antigo | `config/database.php:77` |

### 10.3 Divergências entre fontes

| Fonte diz | O repositório mostra |
|---|---|
| Ata de 2022-05-20: "os jobs carregam o `tenant_id` no payload" (`contexto/atas/2022-05-20-reuniao-tenancy.md:52`) | O job **perdeu** o `tenantId` em `827b1b7`; hoje leva só o id (`app/Jobs/EnviarLembreteAgendamento.php:23`). Motivo: **Needs Input** |
| 380 clínicas em 2022-04 (`docs/postmortems/2022-04-12-deploy-travado.md:18`) e 900 em 2025-02 (`contexto/slack/geral.md:125`) | O comando `tenants:criar` saiu em `827b1b7` (2022-06-28) e nada o substituiu no repositório. Como a produção cria clínicas, usuários, profissionais e agendas desde então: **Needs Input** |
| Slack, 2021-02-17: token revogável, "revogar é apagar a linha", "um token por dispositivo" (`contexto/slack/arquitetura.md:91`, `:93`) | Nada na aplicação apaga tokens, e o mesmo dispositivo pode acumular vários |
| Slack, 2021-11-03: "PR de push notification do app? toca só na api" (`contexto/slack/arquitetura.md:136`) | Não achei commit nem código de push. Desfecho: **Needs Input** |
| Slack, 2023-09-12: no app, o aceite "entra na próxima versão" (`contexto/slack/geral.md:92`) | Nenhum endpoint da API grava `aceita_whatsapp` |
| Slack, 2020-02-17: worker "com supervisor reiniciando se cair" (`contexto/slack/arquitetura.md:42`) | Verdade na época. Hoje não há supervisor nem `restart` no compose |
| Mensagem de `7e10085`: "senha do app na **ficha** do paciente" | O campo está no **cadastro** (`resources/views/pacientes/index.blade.php:54`); a ficha não o tem |
| Mensagem de `3f24942`: "**avisa** a lista de espera" | Só marca e registra em log |

---

## 11. Armadilhas da seção 6 do PLANO

| Armadilha | Resultado |
|---|---|
| S3 de dev é s3mock, embora o Slack fale em minio | **Confirmada, com ajuste.** O Slack estava certo em 2021: foi minio de `72295a3` até `23ac85a` (2025-07-08) |
| E-mail não é mais canal | **Confirmada** |
| mailhog, cron da VPS e `tenants:migrate` não existem mais | **Confirmada** |
| `search_path` não existe mais | **Corrigida.** A troca por clínica acabou; a chave de configuração permanece com valor fixo `public` |
| A ata previa `tenant_id` no payload; o job leva só `agendamentoId` | **Confirmada, com acréscimo.** O job tinha `tenantId` e o perdeu na própria unificação |
| `TenantScope` não filtra sem contexto | **Confirmada**, e o próprio teste demonstra |
| `AvisarListaEspera` só marca e loga | **Confirmada** |
| `docs/ARQUITETURA.md` retrata 2019 | **Confirmada** |
| RDS, ElastiCache e balanceador só nos rastros | **Confirmada.** O conjunto é descrito em abril de 2022; dos três, só o RDS reaparece depois, em fevereiro de 2024 |

**Armadilhas novas:** papéis sem efeito, `TrustProxies` perdido, cadastros sem tela, tabela de redefinição de senha com nome divergente, terceiro valor do backoff nunca usado e feriados móveis parados em 2020.
