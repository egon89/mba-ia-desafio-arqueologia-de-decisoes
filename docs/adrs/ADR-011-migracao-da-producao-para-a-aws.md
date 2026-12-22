# ADR-011: Migração da produção para a AWS

- **Status:** Accepted
- **Data:** 2021-06-07 (data do registro, não da escolha)
- **Decisores:** Needs Input. Rafael Lima registrou a migração no Slack; nenhuma fonte diz quem a decidiu
- **Relações:**
  - supersedes [ADR-004](ADR-004-producao-em-uma-unica-vps.md)

## Contexto e problema

Desde 2019, a produção do Horalis rodava em uma única VPS, contratada e cuidada por Rafael ([ADR-004](ADR-004-producao-em-uma-unica-vps.md)). Aplicação, PostgreSQL e cron dividiam a máquina. Em 2020, entraram também o Redis e o worker da fila de lembretes ([ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)). O deploy era um script executado por SSH.

Em 2021-06-07, Rafael apresentou Thiago Fonseca, que começava naquele dia e ia "cuidar de infra". Minutos depois, escreveu: "e pra registrar aqui: a migração da VPS pra AWS terminou na sexta". A sexta anterior era 2021-06-04.

Esse é o primeiro registro da migração. Nenhuma fonte diz que problema ela resolvia nem quando foi escolhida (Needs Input).

## Fatores de decisão

Nenhuma fonte diz o que pesou na escolha (Needs Input). Juliana Prado respondeu "finalmente" ao aviso, sem explicar. As queixas sobre a VPS em 2020, descritas na ADR-004, não são citadas como motivo.

## Opções consideradas

- **Produção na AWS, com banco e Redis gerenciados.** Registrada por Rafael em 2021-06-07. **Escolhida.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Levar a produção da VPS para a AWS. O registro de Rafael lista o que já estava lá: "RDS, ElastiCache, aplicação e worker rodando lá". Com isso:

- o PostgreSQL passa ao RDS, sem troca de banco ([ADR-001](ADR-001-postgresql-como-banco-de-dados.md));
- o Redis passa ao ElastiCache, e a fila continua nele;
- aplicação e worker rodam na AWS. Nenhuma fonte diz em qual serviço (Needs Input).

Sobre a máquina antiga, há só o aviso "a VPS desliga dia 30". Nenhuma fonte confirma o desligamento.

## Prós e contras das opções

**Produção na AWS, com banco e Redis gerenciados**
- A favor: Needs Input.
- Contra: Needs Input. O que apareceu durante o uso está em Consequências.

## Divergência entre fontes

### Onde a produção roda

- **Documento de arquitetura, 2019-06-14:** "Produção roda numa única VPS". O texto foi revisado pela última vez em 2019-07-03 (`dd800dc`) e continua assim.
- **Slack, 2021-06-07, e postmortem, 2022-04-14:** produção na AWS.

**Adotados: Slack e postmortem**, porque são posteriores e o documento não foi atualizado desde 2019. A remoção dos scripts da VPS (`cad4e26`) aponta para o mesmo lado.

## Consequências

### Positivas

- **Disco do banco criptografado.** Em 2022-05-03, o e-mail da DPO registrou que "o banco na AWS já está com criptografia de disco ativada". Ela ressalvou que isso não protege contra acesso pela aplicação nem contra consultas. Nenhuma fonte diz se essa criptografia veio com a migração nem como era na VPS.
- **Redis gerenciado usado também para sessões.** Em 2021-08-10, Rafael decidiu levar a sessão para o Redis "que a gente já tem no ElastiCache" ([ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).
- **Duas instâncias da aplicação.** Thiago avisou em 2021-08-18: "duas instâncias de volta no balanceador". O postmortem de 2022-04-14 confirma o arranjo. Nenhuma fonte diz por que a segunda foi criada.

### Negativas

- **Anexos e sessões falharam com a segunda instância.** Ela subiu em 2021-08-09, já na AWS, e nenhuma fonte liga a falha à migração em si. No dia seguinte, anexos davam 404 e usuários eram deslogados, porque os dois ficavam no disco de cada servidor. A produção voltou a uma instância até a correção ([ADR-012](ADR-012-anexos-em-bucket-privado-no-s3.md) e [ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).
- **Limite de conexões do banco.** Em 2022-05-20, a ata sobre tenancy registrou que "o limite de conexões do RDS já é uma preocupação hoje". Foi um dos argumentos contra ter um banco por clínica ([ADR-015](ADR-015-schema-unico-com-tenant-id.md)).
- **Parada prevista para atualizar o banco.** Em 2024-02-07, Thiago avisou: "atualização do RDS agendada pra quinta 22h, uns 10 min de indisponibilidade". Nenhuma fonte confirma a execução.

**A VPS única deixou de ser a produção ([ADR-004](ADR-004-producao-em-uma-unica-vps.md)).** Em 2021-06-08, `cad4e26` removeu o script de deploy, o crontab, a configuração do worker e a seção de deploy do README, sem pôr outra no lugar. Em 2022-04-14, o postmortem já descreve o deploy "feito pela pipeline".

**Até quando há evidência.** RDS, ElastiCache e pipeline aparecem só nos rastros, e o balanceador, também na mensagem do `69b2887`. O repositório não tem configuração da infraestrutura de produção. A última menção ao RDS é de 2024-02-07. As de ElastiCache, balanceador e pipeline são do postmortem de 2022-04-14.

**Ajuste de proxy, feito e desfeito.** Em 2021-05-11, antes do registro, Rafael preparou a aplicação "para rodar atrás do load balancer" (`69b2887`): ela passou a confiar em qualquer proxy, e o log de exemplo foi para stderr. O commit não cita a AWS, e nenhuma fonte o liga à migração. Em 2023-07-11, a atualização para o Laravel 10 (`40d1dc9`) retirou essa confiança, sem explicação na mensagem. O efeito em produção é Needs Input.

**SQS.** A revisão da fila prevista em 2020 para uma eventual ida à AWS não aparece nas fontes. A pergunta está na [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md).

## Needs Input

- **Por que sair da VPS, por que a AWS e que alternativas foram avaliadas?** As fontes só registram a migração concluída. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Marcos Teixeira, que já estava no time.
- **Quem decidiu e quando?** O registro é de depois do término, e Thiago só entrou nesse dia. Perguntar a Rafael Lima ou a Helena Duarte, CEO.
- **Em que serviço da AWS rodam a aplicação e o worker, e onde está a pipeline?** O postmortem cita duas instâncias, um contêiner de worker e a pipeline, sem dizer o serviço nem o local. Perguntar a Thiago Fonseca, responsável por infra.
- **O que dispara os lembretes agendados em produção desde o fim do cron da VPS?** O registro de Rafael e o postmortem não citam um agendador. O contêiner `scheduler` entrou em 2021-06-15 (`d93c79b`), mas no compose, que não comprova a produção. Perguntar a Thiago Fonseca, autor do commit.
- **Que efeito teve em produção deixar de confiar em proxies em 2023?** Nenhum rastro comenta a mudança. Perguntar a Rafael Lima, autor do commit, ou a Thiago Fonseca.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: fim da migração (2021-06-07, 09:30 a 09:40), **que sustenta a data desta ADR**; segunda instância e volta a uma (2021-08-10, 09:12 a 11:06); duas instâncias de volta (2021-08-18 08:50); atualização do RDS (2024-02-07 09:40); saída de Rafael (2024-06-28 17:00).
- `docs/postmortems/2022-04-12-deploy-travado.md`, seção Contexto da infraestrutura: RDS, ElastiCache, balanceador, worker e pipeline.
- `contexto/emails/2022-05-03-dpo-criptografia.md`: criptografia de disco no banco.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`: limite de conexões do RDS.
- `docs/ARQUITETURA.md`, seção Infraestrutura: a VPS única, texto de 2019.

**Commits e arquivos**
- `69b2887`, 2021-05-11: `app/Http/Middleware/TrustProxies.php` e o canal de log no .env.example.
- `cad4e26`, 2021-06-08: remove `scripts/deploy.sh`, `scripts/crontab`, `scripts/supervisor/horalis-worker.conf` e a seção de deploy do `README.md`.
- `d93c79b`, 2021-06-15: contêiner `scheduler` em `docker-compose.yml`.
- `40d1dc9`, 2023-07-11: desfaz a confiança em proxies em `app/Http/Middleware/TrustProxies.php`.
