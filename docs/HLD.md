# Horalis: High Level Design do estado atual

Retrato do sistema no HEAD do repositório, conferido no código. A aplicação não foi executada: o que aparece aqui vem da leitura do código e da configuração, e o que depende do comportamento padrão do Laravel está indicado.

Sobre a produção, o repositório não traz infraestrutura nem pipeline. O que se sabe dela vem de rastros datados e está separado em [Produção](#produção-o-que-dizem-os-rastros). O `docker-compose.yml` descreve o ambiente de desenvolvimento.

O documento `docs/ARQUITETURA.md` retrata 2019 e não serve de referência para o estado atual. As decisões por trás das escolhas estão nas [ADRs](adrs/README.md).

## Objetivo técnico

Agendamento de consultas para várias clínicas em um mesmo sistema, com:

- um painel web para a equipe da clínica: agenda, pacientes, agendamentos, anexos, profissionais e lista de espera;
- uma API para o app do paciente: horários livres, marcar, reagendar, listar e cancelar;
- o lembrete da consulta por WhatsApp ou SMS, com 24 horas de antecedência;
- o isolamento dos dados de cada clínica e a cifragem de CPF e notas clínicas.

O app do paciente não está neste repositório.

## Arquitetura geral

A Horalis é um [monólito Laravel com telas em Blade](adrs/ADR-002-monolito-laravel-com-telas-em-blade.md), em PHP 8.2 e Laravel 10, sobre [PostgreSQL](adrs/ADR-001-postgresql-como-banco-de-dados.md). O painel e a API moram no mesmo código. O mesmo código roda em três processos: o que atende HTTP (app), o que consome a fila (worker) e o que dispara tarefas agendadas (scheduler).

As clínicas compartilham [um único schema, com a coluna `tenant_id`](adrs/ADR-015-schema-unico-com-tenant-id.md), filtrada pela aplicação.

### Containers do ambiente de desenvolvimento

| Container | Imagem | Responsabilidade | Porta no host |
|---|---|---|---|
| nginx | nginx:1.27.5-alpine | Arquivos estáticos e repasse ao PHP por FastCGI | 8080 |
| app | gerada por `docker/Dockerfile` (PHP-FPM 8.2.34) | Painel e API. Na subida, espera o banco, roda as migrations e o seed | nenhuma |
| worker | a mesma do app | Consome as filas notificacoes e default | nenhuma |
| scheduler | a mesma do app | Roda o agendador do Laravel | nenhuma |
| postgres | postgres:16.15-alpine | Banco relacional, único serviço com volume nomeado | nenhuma |
| redis | redis:7.2.16-alpine | Fila, sessões, travas e contadores | nenhuma |
| s3 | adobe/s3mock:4.7.0 | Armazenamento de anexos, no lugar do Amazon S3 | 9090 |

O worker e o scheduler só sobem depois que o app fica saudável, isto é, depois das migrations e do seed (`docker/entrypoint.sh`).

O Redis tem quatro usos: [fila de jobs](adrs/ADR-006-fila-no-redis-com-worker-dedicado.md), [sessões do painel](adrs/ADR-013-sessoes-do-painel-no-redis.md), travas (a marca de lembrete já enfileirado e a do agendador) e contadores do limite de requisições. Ele não é usado como cache de leitura: consultas e telas vão ao banco.

### Sistemas externos

| Sistema | Uso | Acesso |
|---|---|---|
| App do paciente | Cliente da API | HTTP com JSON e token Bearer |
| WhatsApp Cloud API (Meta) | Canal principal de lembrete | HTTPS, timeout de 10 s |
| Twilio | SMS, canal de reserva | HTTPS, timeout de 10 s |
| Amazon S3 | [Anexos](adrs/ADR-012-anexos-em-bucket-privado-no-s3.md) em produção | API do S3 |
| Sentry | Exceções não tratadas | SDK do Sentry |

No `.env.example`, os dois canais usam o driver log e o DSN do Sentry está vazio: subindo o ambiente como está, nenhum dos três é chamado. Não há rota que receba retorno da Meta ou do Twilio.

### Produção: o que dizem os rastros

Nada abaixo pode ser confirmado pelo repositório.

- Em 2021-06-07, a [migração para a AWS](adrs/ADR-011-migracao-da-producao-para-a-aws.md) foi dada como terminada, com RDS, ElastiCache, aplicação e worker (`contexto/slack/arquitetura.md`).
- Em abril de 2022, o [postmortem](postmortems/2022-04-12-deploy-travado.md) descrevia RDS com uma instância, duas instâncias da aplicação atrás de um balanceador, um container de worker, ElastiCache para fila e sessões, Sentry e deploy por pipeline.
- O RDS volta a ser citado em fevereiro de 2024, e o worker e o Twilio em março de 2024. Para o balanceador, o número de instâncias, o ElastiCache e a pipeline, não há fonte posterior a 2022.
- Os anexos foram para o S3 em agosto de 2021, com o bucket e a role dados como prontos em 2021-08-12 (`contexto/slack/arquitetura.md`).
- Em 2022-05-03, a DPO se referia ao banco na AWS como já tendo criptografia de disco (`contexto/emails/2022-05-03-dpo-criptografia.md`).
- Um ambiente de staging é citado em 2022-09-14 e em 2023-07-05 (`contexto/slack/arquitetura.md`).

Número atual de instâncias, serviço da AWS que roda a aplicação, onde roda o scheduler, onde termina o TLS, backup, guarda das chaves e se a imagem do `docker/Dockerfile` é a de produção: Needs Input.

## Componentes

Componentes do código, usados pelos três processos.

| Componente | Responsabilidade |
|---|---|
| Controllers do painel (`app/Http/Controllers`) | Login, agenda, agendamentos, anexos, pacientes, profissionais e lista de espera. Respondem com views Blade |
| Controllers da API v1 (`app/Http/Controllers/Api/V1`) | Token, horários livres e agendamentos |
| AgendamentoResource | Formato JSON do agendamento na API |
| Middlewares web e api (`app/Http/Kernel.php`) | Sessão e CSRF no painel; limite de requisições na API |
| IdentificarTenant | Define a clínica da requisição a partir do usuário ou paciente autenticado |
| TenantContext, TenantScope, BelongsToTenant (`app/Tenancy`) | Guardam a clínica ativa, filtram as consultas e preenchem `tenant_id` |
| Disponibilidade (`app/Agenda`) | Horários livres, conflito, feriados e bloqueios |
| ArmazenamentoAnexos | Grava o anexo no S3 e assina a URL de download |
| HashCpf e casts dos models | [Cifragem de CPF e notas clínicas, e hash para busca por CPF](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md) |
| Regra Cpf | Valida os dígitos do CPF no cadastro |
| Handler (`app/Exceptions`) | Envia ao Sentry as exceções não tratadas |
| AgendamentoStatusAlterado, RegistrarMudancaDeStatus, AvisarListaEspera | Evento de mudança de status e seus dois listeners, síncronos |
| EnfileirarLembretes | Comando que seleciona os agendamentos e despacha os jobs |
| EnviarLembreteAgendamento | Job que revalida o agendamento, monta a mensagem e envia |
| CanalLembrete, FabricaDeCanais, CanalComFallback, WhatsAppCloud, SmsTwilio, LogCanal, Telefone (`app/Lembretes`) | [Interface única de canais](adrs/ADR-007-interface-unica-para-canais-de-lembrete.md), [SMS pelo Twilio](adrs/ADR-008-lembretes-por-sms-com-twilio.md) e [WhatsApp como canal principal](adrs/ADR-016-whatsapp-como-canal-principal-de-lembretes.md) |
| RelatorioFaltas, CriptografarDadosPacientes (`app/Console/Commands`) | Comandos manuais |

A ADR-016 emenda as ADRs 007 e 008: o canal é hoje uma cadeia, WhatsApp e depois SMS, na mesma ordem para todas as clínicas (`config/lembretes.php`).

## Fluxo de requisição

### Painel

Exemplo, abrir a agenda (GET /agenda):

1. O nginx repassa a requisição ao PHP-FPM no app.
2. O grupo web trata cookies, sessão (lida no Redis) e CSRF.
3. O middleware auth exige a sessão; sem ela, redireciona para o login.
4. IdentificarTenant define a clínica do usuário.
5. O controller valida data e profissional e consulta os agendamentos. TenantScope acrescenta o filtro por `tenant_id`.
6. A resposta é a view Blade.

Criar um agendamento pelo painel (POST /agendamentos) valida os ids dentro da clínica, calcula o fim pela duração do serviço, recusa dia bloqueado e horário em conflito e grava.

O upload de anexo aceita pdf, jpg, jpeg, png e txt, até 10 MB. O arquivo é gravado no S3, sob um prefixo da clínica e do agendamento, e depois registrado no banco. No download, a aplicação busca o anexo no escopo da clínica, assina uma URL de 10 minutos e redireciona: o navegador baixa direto do armazenamento. Em desenvolvimento, a URL usa o endereço público do s3 (porta 9090).

### API

A API é [REST, com a versão na URL](adrs/ADR-009-api-rest-com-versao-na-url.md), e autentica o paciente com [tokens opacos do Sanctum](adrs/ADR-010-tokens-opacos-do-sanctum-para-o-app.md), emendada pela ADR-015 quanto à identificação da clínica.

Obter o token (POST /api/v1/auth/token):

1. O app envia email, senha, o slug da clínica e, se quiser, o nome do dispositivo.
2. A aplicação localiza a clínica pelo slug, busca o paciente nela e confere a senha.
3. Sucesso responde 201 com o token. Falha responde 422 com uma mensagem única.

Marcar um horário (POST /api/v1/agendamentos):

1. O Sanctum identifica o paciente pelo token, e o limite de 60 requisições por minuto é aplicado.
2. IdentificarTenant define a clínica pelo dono do token.
3. O controller valida os dados e resolve o serviço e, se houver, o agendamento a reagendar.
4. Em uma transação, trava a linha do profissional.
5. Horário em conflito responde 409; horário fora da agenda do profissional, 422.
6. Cria o agendamento, cancela o anterior no reagendamento e responde 201.

### Lembrete

1. A cada 10 minutos, o scheduler roda `lembretes:enfileirar`, sem sobreposição de execuções.
2. Para cada clínica, o comando usa o horário local dela e busca os agendamentos agendados ou confirmados, sem lembrete, que começam nas próximas 24 horas, com filtro explícito por `tenant_id`.
3. Uma marca no Redis, válida por uma hora, impede enfileirar o mesmo agendamento de novo nesse intervalo.
4. Cada job vai para a fila notificacoes levando só o id do agendamento.
5. O worker recarrega o agendamento, sem definir clínica no contexto, e desiste se ele não existir, não estiver ativo ou já tiver lembrete.
6. A mensagem leva o primeiro nome do paciente, a clínica, data, hora, profissional e o link de teleconsulta, se houver.
7. O WhatsApp é tentado se o paciente aceitou e tem telefone. Sem aceite, ou se a chamada falhar, sai SMS.
8. Com sucesso, o job grava `lembrete_enviado_em`. Se nenhum canal enviar, o job falha e volta à fila, com 3 tentativas e esperas de 30 e 120 segundos. Esgotadas, vai para `failed_jobs`. O envio não é abandonado ali: passada a hora da marca, um agendamento ainda sem `lembrete_enviado_em` e dentro da janela de 24 horas é enfileirado de novo, com outras 3 tentativas.

Os limites de tempo são 30 s para o job, 60 s para o worker e 90 s para a fila devolver um job reservado.

## Modelo de dados

Um schema, `public`. A tabela tenants é o cadastro das clínicas, com nome, slug e fuso.

| Tabela | Conteúdo principal | `tenant_id` |
|---|---|---|
| tenants | Clínica; slug único | é a própria clínica |
| users | Equipe: nome, e-mail (único em todo o sistema), senha, papel | obrigatório, sem chave estrangeira |
| profissionais | Nome, especialidade, registro, e-mail, ativo | aceita nulo |
| servicos | Nome e duração em minutos | aceita nulo |
| disponibilidades | Faixas de atendimento por dia da semana | aceita nulo |
| bloqueios | Período bloqueado, de um profissional ou da clínica toda | aceita nulo |
| pacientes | Nome, CPF cifrado, `cpf_hash`, telefone, e-mail (único por clínica), nascimento, senha, `aceita_whatsapp` | aceita nulo |
| agendamentos | Paciente, profissional, serviço, início, fim, status, notas cifradas, convênio, link de teleconsulta, `lembrete_enviado_em` | aceita nulo |
| anexos | Caminho no armazenamento, nome original, tipo e tamanho | aceita nulo |
| lista_espera | Paciente, data desejada, profissional e serviço opcionais, observação, `avisado_em` | obrigatório |
| personal_access_tokens | Tokens do app | não tem |
| failed_jobs | Jobs que esgotaram as tentativas | não tem |
| password_resets | Criada, sem uso | não tem |

A clínica tem muitos registros de cada tabela de negócio. Paciente, profissional e serviço têm muitos agendamentos, e cada agendamento pode ter vários anexos.

Os status são agendado, confirmado, cancelado, faltou e realizado, definidos no model, sem restrição no banco.

CPF e notas clínicas são cifrados pela aplicação com AES-256-CBC. A busca por CPF usa um HMAC-SHA256 com chave própria, e senhas são guardadas como hash. Nome, telefone, e-mail, nascimento, convênio e nome do arquivo anexado ficam em texto claro.

Início e fim de um agendamento são gravados sem fuso, na hora local da clínica. Os carimbos gerados pela aplicação usam America/Sao_Paulo, fuso fixo em `config/app.php`.

A teleconsulta é só uma URL digitada no painel. O sistema não cria sala nem se integra a um serviço de vídeo.

## Interfaces públicas

### Painel

Autenticação por sessão. Fora login, logout (só sessão), health e as rotas registradas por pacotes, as rotas exigem usuário e clínica.

| Método e rota | Função |
|---|---|
| GET /health | Responde um valor fixo, sem autenticação |
| GET e POST /login, POST /logout | Entrada e saída |
| GET / e GET /agenda | Agenda do dia, filtrável por data e profissional |
| GET /agendamentos/novo, POST /agendamentos | Novo agendamento |
| PATCH /agendamentos/{id}/status | Muda o status |
| POST /agendamentos/{id}/anexos, GET /anexos/{id} | Envia e baixa anexo |
| GET e POST /pacientes, GET /pacientes/busca, GET /pacientes/{id} | Lista, cadastro, busca por CPF e ficha |
| GET /profissionais | Profissionais e suas faixas de atendimento |
| GET /lista-espera | Lista de espera |

Erro de validação volta à página anterior com as mensagens. Os pacotes instalados registram rotas próprias que não aparecem em `routes/web.php`.

### API v1

Prefixo /api/v1. Todas as rotas, menos a de token, exigem o token.

| Método e rota | Entrada | Respostas principais |
|---|---|---|
| POST /auth/token | email, senha, clinica, dispositivo opcional | 201, 422, 429 |
| GET /horarios | profissional_id, servico_id, data | 200, 401, 404, 422 |
| GET /agendamentos | página | 200, 20 itens por página |
| POST /agendamentos | profissional_id, servico_id, inicio; convenio e reagendar_de opcionais | 201, 404, 409, 422 |
| DELETE /agendamentos/{id} | | 204, 404 |

A resposta de agendamento traz datas, status, link, convênio, profissional e serviço. Não traz notas clínicas nem anexos. O app precisa dos ids de profissional e de serviço, mas não há rota que os liste (como ele os obtém: Needs Input).

O formato JSON dos erros de validação e de autenticação depende de o cliente enviar o cabeçalho Accept de JSON; sem ele, o padrão do Laravel é redirecionar.

### Linha de comando

| Comando | Função | Agendado |
|---|---|---|
| `lembretes:enfileirar` | Enfileira os lembretes | a cada 10 minutos |
| `relatorios:faltas` | Taxa de faltas por profissional de uma clínica, por padrão no mês anterior | não |
| `pacientes:criptografar` | Cifra CPF e notas gravados em texto claro | não |

## Escalabilidade

O que permite mais de uma instância da aplicação:

- sessões no Redis e anexos no S3, sem estado de login ou arquivo de anexo no disco da instância;
- travas e contadores no Redis, compartilhados;
- envio do lembrete fora da requisição, em processo próprio.

A migration roda uma vez para todas as clínicas.

O que pesa conforme o volume cresce:

- a tela de novo agendamento carrega todos os pacientes da clínica em uma lista (`app/Http/Controllers/AgendamentoController.php`);
- a busca por nome usa `ilike` com curinga dos dois lados, sem índice sobre o nome (`app/Http/Controllers/PacienteController.php`);
- a agenda filtra pela data de `inicio`, e não há índice por clínica e início (`database/migrations`);
- o enfileirador faz uma consulta por clínica a cada execução (`app/Console/Commands/EnfileirarLembretes.php`);
- o compose declara um worker, que processa um job por vez;
- não há índice em `agendamentos.paciente_id` nem em `anexos.agendamento_id` (`database/migrations`);
- cada subida do app roda as migrations e o seed (`docker/entrypoint.sh`);
- o agendamento do comando não usa `onOneServer` (`app/Console/Kernel.php`).

Como referência de volume, apenas por rastros: cerca de 30 mil pacientes na maior clínica em 2023-06 e 900 clínicas ativas em 2025-02 (`contexto/slack/geral.md`).

## Segurança

### Isolamento entre clínicas

O isolamento é da aplicação. TenantScope filtra por `tenant_id` os models User, Paciente, Profissional, Servico, Disponibilidade, Bloqueio, Agendamento, Anexo e ListaEspera quando há uma clínica no contexto. No HTTP autenticado, IdentificarTenant a define. No comando de lembretes, no relatório e no listener da lista de espera, o filtro é escrito à mão. As regras de validação que consultam o banco também filtram a clínica explicitamente. Não há Row Level Security nas migrations.

Há testes de isolamento para ficha, agenda, busca por CPF, status, anexo e cancelamento pela API (`tests/Feature/Tenancy`).

### Autenticação e acesso

- Painel: sessão de 120 minutos, renovada no login. A opção de manter conectado usa o token de "lembrar" do Laravel.
- API: token opaco sem expiração. Cada login cria um token novo.
- Os papéis admin, recepção e profissional são gravados e exibidos, mas não restringem acesso.
- A API permite 60 requisições por minuto: por paciente nas rotas protegidas e por IP no login da API. Pelo padrão do Laravel, a requisição sem token é recusada antes de ser contada.
- CORS da API aberto a qualquer origem, sem credenciais (`config/cors.php`).
- Cookie de sessão HttpOnly e SameSite lax; o atributo Secure depende de variável que o `.env.example` não define.
- As chaves `APP_KEY` e `CPF_HASH_KEY` do `.env.example` são de desenvolvimento.

## Observabilidade

| Item | O que há | Limite |
|---|---|---|
| Health check | GET /health | Responde valor fixo, sem testar o banco. Está no grupo web, então passa pela sessão no Redis |
| Saúde dos containers | app, postgres e redis | nginx, worker, scheduler e s3 não têm verificação; a do app só confere o arquivo criado na subida |
| Log | stderr, pelo `.env.example` | Sem formato estruturado configurado nem identificador de correlação |
| Eventos registrados | Mudança de status, horário liberado para a lista de espera, falha de canal | O envio real bem-sucedido não gera log |
| Erros | Sentry, para exceções não tratadas, com `send_default_pii` desligado. Os logs da aplicação acompanham o evento, e mensagens de erro podem carregar dados pessoais | Tracing zerado no exemplo; alertas não estão no repositório |
| Filas | Jobs esgotados em `failed_jobs` | Sem painel nem alerta de fila no repositório |
| Métricas | Nenhuma própria da aplicação | |

## Riscos

Leitura do código atual. Cada item aponta o arquivo que o demonstra.

### Alta atenção

| Risco | Onde se vê |
|---|---|
| Nenhum proxy é confiável. Se houver um balanceador à frente, a aplicação verá o IP dele: os logins da API dividiriam o mesmo limite de requisições, e o HTTPS terminado nele não seria reconhecido. A confiança existia (`69b2887`) e saiu em `40d1dc9` | `app/Http/Middleware/TrustProxies.php` |
| Sem clínica no contexto, o filtro não se aplica e não há erro. Código novo em job ou comando que esqueça o filtro lê todas as clínicas | `app/Tenancy/TenantScope.php` |
| Não há autorização por papel: qualquer usuário da clínica vê CPF e notas clínicas | `app/Providers/AuthServiceProvider.php`, `resources/views/pacientes/show.blade.php` |
| Se a variável do driver faltar, o canal é o log: o job registra a mensagem, não envia e marca o lembrete como enviado | `config/lembretes.php`, `app/Lembretes/FabricaDeCanais.php` |
| O painel confere o conflito e grava sem transação nem trava, e o banco não impede sobreposição. A trava da API não protege contra o painel | `app/Http/Controllers/AgendamentoController.php` |
| O login do painel não tem limite de tentativas | `routes/web.php`, `app/Http/Controllers/Auth/LoginController.php` |
| Token do app não expira e a aplicação não tem como revogá-lo | `config/sanctum.php`, `routes/api.php` |

### Média atenção

| Risco | Onde se vê |
|---|---|
| A lista de feriados móveis termina em 2020: Carnaval, Sexta-feira Santa e Corpus Christi dos anos seguintes ficam abertos, salvo bloqueio cadastrado | `config/feriados.php` |
| Telefone com até 9 dígitos recebe o DDD 11, e o lembrete de clínica de outra região pode ir a outra pessoa | `app/Lembretes/Telefone.php` |
| Uma falha entre o envio e a gravação, ou um timeout depois de o provedor aceitar, repete a mensagem. Como o agendamento sem `lembrete_enviado_em` volta à fila a cada hora, a repetição pode continuar além das 3 tentativas | `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php` |
| A reserva por SMS só reage a erro na chamada: mensagem aceita pela Meta e não entregue não gera SMS | `app/Lembretes/CanalComFallback.php`, `app/Lembretes/Canais/WhatsAppCloud.php` |
| O aceite de WhatsApp só é coletado no cadastro: não há edição de paciente, e a API não o grava | `app/Http/Controllers/PacienteController.php`, `routes/web.php` |
| A lista de espera só grava `avisado_em` e um log; ninguém recebe mensagem, e a tela exibe a data na coluna Avisado | `app/Listeners/AvisarListaEspera.php`, `resources/views/lista-espera/index.blade.php` |
| O paciente pode cancelar agendamento em qualquer status, inclusive realizado ou faltou, o que altera o relatório de faltas | `app/Http/Controllers/Api/V1/AgendamentoController.php` |
| Reativar um agendamento cancelado não confere conflito | `app/Models/Agendamento.php`, `app/Http/Controllers/AgendamentoController.php` |
| Com a `APP_KEY` trocada, CPF e notas deixam de ser lidos, e o comando de cifragem cifraria de novo o que já está cifrado | `app/Console/Commands/CriptografarDadosPacientes.php` |
| Sem `CPF_HASH_KEY`, o hash é calculado com chave vazia, sem erro | `app/Criptografia/HashCpf.php` |
| Se o scheduler for morto durante o enfileiramento, a trava contra sobreposição fica no Redis. Pelo padrão do Laravel, ela vale 24 horas, e nesse período nenhum lembrete seria enfileirado (não executado) | `app/Console/Kernel.php` |
| O CPF repetido é conferido só na aplicação; o índice não é único | `app/Http/Controllers/PacienteController.php`, `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php` |
| O banco aceita registro sem clínica em sete tabelas | `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php` |
| Clínicas, usuários, profissionais, serviços, disponibilidades, bloqueios e entradas da lista de espera não têm tela, rota nem comando de criação; no repositório, só o seed e os testes os criam. O comando que criava a clínica e o usuário admin, `tenants:criar`, saiu em `827b1b7`; os demais nunca tiveram criação na aplicação. Como a produção faz: Needs Input | `routes/web.php`, `database/seeders` |
| Se o job passar de 30 s, o padrão do Laravel é encerrar o processo do worker (não executado aqui). O compose não declara `restart` | `app/Jobs/EnviarLembreteAgendamento.php`, `docker-compose.yml` |
| Fila, sessões, travas e contadores ficam no mesmo Redis; no compose, sem volume nem senha | `docker-compose.yml` |

### Baixa atenção

| Risco | Onde se vê |
|---|---|
| O driver log grava telefone e texto do lembrete | `app/Lembretes/Canais/LogCanal.php` |
| O campo `usuario_id` do log de status recebe id da equipe no painel e id de paciente na API | `app/Listeners/RegistrarMudancaDeStatus.php` |
| Se a gravação no banco falhar, o arquivo fica órfão no armazenamento | `app/Anexos/ArmazenamentoAnexos.php` |
| Quem tiver a URL assinada baixa o anexo enquanto ela valer | `app/Anexos/ArmazenamentoAnexos.php` |
| Toda subida do app roda migrations e seed; num banco sem clínicas, o seed cria clínicas de demonstração com senha conhecida | `docker/entrypoint.sh`, `database/seeders/DatabaseSeeder.php` |
| O painel aceita agendar no passado, fora da faixa de atendimento e com profissional inativo | `app/Http/Controllers/AgendamentoController.php` |
