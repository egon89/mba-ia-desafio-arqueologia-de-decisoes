# ADR-006: Fila no Redis com worker dedicado

- **Status:** Accepted
- **Data:** 2020-02-12
- **Decisores:** Rafael Lima (fechou a decisão); Marcos Teixeira (propôs a fila e o Redis e ficou com a implementação); Juliana Prado (concordou com o Redis e pediu a trava contra duplicados)
- **Relações:**
  - supersedes [ADR-005](ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md)
  - relates to [ADR-003](ADR-003-um-schema-por-clinica.md)
  - relates to [ADR-004](ADR-004-producao-em-uma-unica-vps.md)
  - relates to [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)

## Contexto e problema

O comando `lembretes:enviar`, chamado pelo cron a cada 10 minutos, buscava os agendamentos das próximas 24 horas e enviava os e-mails um a um ([ADR-005](ADR-005-envio-sincrono-de-lembretes-por-comando-agendado.md)).

Em 2020-02-11, Marcos contou no Slack que a Clínica Movimento voltara a reclamar: pacientes recebiam o mesmo lembrete duas vezes, "às vezes três". No log, a execução da véspera, às 18h, "levou 14 min pra rodar". A seguinte "começa antes da anterior acabar e as duas pegam os mesmos agendamentos". Juliana apontou a origem da demora: "o envio é síncrono, uma conexão smtp por e-mail, e o smtp da VPS fica lento de tarde". Ainda no dia 11, Rafael decidiu "tirar o envio de dentro do comando", e Marcos sugeriu uma fila. Faltava escolher onde ela ficaria, o que foi discutido no dia seguinte.

## Fatores de decisão

Todos vêm do Slack, de 2020-02-11 e 2020-02-12:

- **Resolver a duplicação e também o tempo de execução.** Juliana separou os dois problemas ao avaliar o `withoutOverlapping`.
- **Não pesar no Postgres.** Segundo Rafael, ele "já fica apertado na VPS de tarde".
- **Não abrir conta na AWS só para ter fila.** Condição de Rafael.

## Opções consideradas

- **Só o `withoutOverlapping`**, que impede uma execução do comando de começar antes de a anterior acabar. Levantada por Rafael "como paliativo".
- **Fila com o driver database**, em uma tabela do Postgres. Listada por Marcos.
- **Fila no SQS**, da AWS. Listada por Marcos.
- **Fila no Redis com worker dedicado.** Listada e depois proposta por Marcos. **Escolhida.**

## Decisão

Separar a seleção do envio. Rafael fechou assim, em 2020-02-12: "redis + worker dedicado. o comando vira `lembretes:enfileirar`, só seleciona o que tem que sair e despacha um job por lembrete". O combinado no Slack inclui:

- um contêiner de Redis na VPS e o worker em um contêiner separado;
- o job `EnviarLembreteAgendamento` em uma fila própria, `notificacoes`, separada da default "pq vai ter outras coisas lá";
- o `withoutOverlapping` no agendamento do comando, como complemento da fila;
- uma trava por agendamento, para "não despachar o mesmo lembrete duas vezes se o worker atrasar".

## Prós e contras das opções

Tudo nesta seção vem do Slack, de 2020-02-11 e 2020-02-12.

**Só o `withoutOverlapping`**
- A favor: "resolve a duplicação" (Juliana).
- Contra: não resolve o tempo, porque "a execução seguinte só pula e os lembretes atrasam" (Juliana).

**Driver database**
- A favor: "é o mais fácil, não precisa subir nada novo, só a tabela jobs" (Marcos).
- Contra: o worker faria "polling e lock na tabela jobs o tempo todo", o que pesaria no Postgres. Havia ainda "a dúvida de em qual schema essa tabela ficaria" (Rafael); cada clínica tinha o seu ([ADR-003](ADR-003-um-schema-por-clinica.md)).

**SQS**
- A favor: "seria legal" (Juliana), sem dizer por quê (Needs Input).
- Contra: "a gente nem tá na aws" (Juliana). Rafael não abriria conta "só pra ter fila" e completou: "se um dia a gente for pra lá a gente revê".

**Redis com worker dedicado**
- A favor: "é leve" (Juliana).
- Contra: se o worker atrasar, o comando pode despachar o mesmo lembrete de novo (Juliana). Ela não ligou isso ao Redis: vale para qualquer desenho com worker. Mitigação combinada: a trava.

## Divergência entre fontes

### Como o worker rodava na VPS

No Slack, em 2020-02-17, Marcos descreveu o "worker rodando no container `worker`, com supervisor reiniciando se cair". No repositório (`e4cf1d5`), são duas peças distintas: o serviço `worker` do compose roda sem supervisor, e a configuração do supervisor, destinada à VPS, executa o worker a partir de /var/www/horalis, fora de contêiner. O script de deploy da VPS, no mesmo commit, também reinicia a fila direto no servidor. **Nenhuma versão foi adotada** (Needs Input). As duas confirmam o worker dedicado, que é o que esta ADR registra.

### Onde estavam os jobs reprocessados em 2022-04-12

O postmortem de 2022-04-14 diz que os jobs de lembrete "ficaram no Redis e puderam ser reprocessados". A linha do tempo do mesmo documento diz que os "jobs falhos" foram "reenviados com `queue:retry`". Esse comando lê os jobs falhos, que `config/queue.php` manda guardar na tabela `failed_jobs`, no banco. **Adotada: a linha do tempo com a configuração**, para os jobs que falharam. A frase sobre o Redis pode se referir aos que ainda esperavam na fila, mas o postmortem não faz essa distinção.

### Quando a trava entrou

Ela foi pedida em 2020-02-12, mas só chegou ao repositório em 2020-02-27 (`8142e75`), dez dias depois do aviso de que a fila estava no ar. Nenhuma fonte explica o intervalo.

## Consequências

### Positivas

- **Comando rápido.** Em 2020-02-17, Juliana relatou: "o enfileirar tá rodando em 3 segundos agora".
- **Nenhuma nova reclamação no primeiro dia.** Em 2020-02-18, Marcos escreveu: "nenhuma reclamação de duplicado desde ontem". A trava ainda não existia no repositório.
- **Redis aproveitado para outro fim.** Em 2021-08-10, Rafael decidiu levar as sessões do painel para o Redis "que a gente já tem no ElastiCache" ([ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).

### Negativas

- **Sem procedimento para pausar o worker.** Em 2022-04-12, durante uma migration demorada, o worker seguiu processando lembretes de clínicas ainda não migradas, e os jobs falharam até Marcos pausá-lo, às 13h20. O postmortem atribui a causa raiz à migration e ao deploy, não à fila. Ele estima cerca de 1.900 lembretes atrasados e 300 não enviados. A pausa automática nos deploys virou tarefa de Marcos, com prazo em 2022-04-29, e nenhum commit a registra. A pipeline de deploy não está no repositório.
- **Lembretes presos e repetidos em 2024-03-11.** Com o Twilio instável, o worker encerrava o job antes do limite dele, "ele voltava pra fila, e às vezes o SMS já tinha saído" (Thiago Fonseca, Slack, 2024-03-12). Os limites foram ajustados no mesmo dia (`83763e2`), sem mudar a decisão. No dia 13, Thiago informou: "nenhum job preso desde ontem".

**Na ida para a AWS, a fila continuou no Redis.** Em 2021-06-07, Rafael registrou "RDS, ElastiCache, aplicação e worker rodando lá" ([ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)). O postmortem de 2022 confirma o ElastiCache "para fila e sessões" e um contêiner de worker. Nenhuma fonte consultada menciona a revisão do SQS prevista em 2020.

## Needs Input

- **O SQS foi reavaliado na migração para a AWS?** Rafael disse em 2020 que a escolha seria revista, e as fontes só mostram o Redis mantido. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Marcos Teixeira, que participou da discussão de 2020.
- **Que vantagem o time via no SQS?** Só há o "seria legal" de Juliana. Perguntar a Marcos Teixeira, que listou a opção, ou a Juliana Prado, que deixou a empresa em 2023-12-19.
- **Na VPS, o worker rodava em contêiner ou direto no servidor?** Slack e repositório divergem, como descrito acima. Perguntar a Marcos Teixeira, autor do aviso e da configuração.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: problema e primeira ideia (2020-02-11, 09:14 a 09:36); opções e decisão (2020-02-12, 10:10 a 10:29), **que sustentam a data desta ADR**; fila no ar e resultado (2020-02-17 09:40 a 2020-02-18 09:05); AWS (2021-06-07 09:35); sessões (2021-08-10 11:06); ajuste de limites (2024-03-12 09:50 a 2024-03-13 11:20); saída de Rafael (2024-06-28 17:00).
- `docs/postmortems/2022-04-12-deploy-travado.md`: incidente, infraestrutura da época e ação sobre o worker.
- `contexto/slack/geral.md`: saída de Juliana (2023-12-19 17:30).

**Commits e arquivos**
- `e4cf1d5`, 2020-02-12: Redis e worker em `docker-compose.yml`; `scripts/supervisor/horalis-worker.conf`, removido em 2021-06-08 (`cad4e26`).
- `2fb26b9`, 2020-02-13: `app/Jobs/EnviarLembreteAgendamento.php`; Redis vira o padrão em `config/queue.php`.
- `d79772d`, 2020-02-17: `app/Console/Commands/EnfileirarLembretes.php` substitui o comando antigo, às 16:10, horas depois do aviso de fila no ar (09:40); `withoutOverlapping` em `app/Console/Kernel.php`.
- `6252025`, 2020-02-19: tabela `failed_jobs`, em `database/migrations/2019_08_19_000000_create_failed_jobs_table.php`.
- `8142e75`, 2020-02-27: trava contra duplicados, com validade de uma hora.
- `83763e2`, 2024-03-12: ajuste dos limites do job e do worker.
