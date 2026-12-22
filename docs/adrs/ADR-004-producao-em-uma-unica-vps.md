# ADR-004: Produção em uma única VPS

- **Status:** Superseded
- **Data:** 2019-04-02
- **Decisores:** Rafael Lima (contratou a VPS e ficou responsável pelo servidor); Helena Duarte e Juliana Prado (participantes da reunião)
- **Relações:**
  - superseded by [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)

## Contexto e problema

No kickoff técnico de 2019-04-02, o Horalis precisava de um lugar para rodar em produção. O prazo era de três meses, com três clínicas parceiras usando o sistema no começo de julho. O time técnico tinha duas pessoas, Rafael e Juliana.

A ata trata a hospedagem em uma linha, entre os "outros pontos de stack". Na mesma reunião ficou decidido fazer um monólito Laravel ([ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md)).

## Fatores de decisão

Nenhuma fonte diz o que pesou na escolha (Needs Input). O prazo e a experiência do time aparecem na ata como motivos da stack, não da hospedagem.

## Opções consideradas

- **Uma VPS contratada por Rafael.** Registrada na ata de 2019-04-02. **Escolhida.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Hospedar a produção em uma VPS. A ata registra: "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups". O envio de e-mail usaria o "SMTP do provedor da VPS por enquanto", e Rafael ficou de deixar o ambiente na VPS pronto até 05/04.

A ata não detalha o que rodaria na máquina. Quem descreve isso é o documento de arquitetura, escrito por Rafael em 2019-06-14 (`fd9a487`): "Produção roda numa única VPS: nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor". Aplicação e banco dividiam, portanto, a mesma máquina.

## Prós e contras das opções

**Uma VPS contratada por Rafael**
- A favor: Needs Input.
- Contra: Needs Input. Os problemas vistos durante o uso estão em Consequências.

## Divergência entre fontes

### Quem fazia os backups

- **Ata, 2019-04-02:** Rafael "cuida do servidor e dos backups".
- **Slack, 2020-05-06:** Marcos Teixeira pergunta "quem cuida dos backups?" e Rafael responde: "eu. tem dump velho lá, limpo hoje".
- **Documento de arquitetura, 2019-06-14:** "backup diário do banco feito pelo provedor". O texto continuou igual na revisão de julho de 2019 (`dd800dc`).

**Nenhuma versão foi adotada.** O documento também é de Rafael, e nenhuma fonte explica a diferença. Needs Input.

## Consequências

### Positivas

- **MVP no ar no prazo.** Em 2019-07-01, Rafael avisou no Slack: "MVP no ar pras três parceiras". A fonte não atribui o resultado à hospedagem.
- **Deploy por um único script.** Desde 2019-06-25 (`48fa4b5`), um script acessava a VPS por SSH, atualizava o código, rodava as migrations e recarregava o PHP. Ele colocava o sistema em manutenção no começo e o liberava antes de recarregar o PHP.

### Negativas

- **Banco apertado.** Em 2020-02-12, Rafael disse que o Postgres "já fica apertado na VPS de tarde". Foi um dos argumentos dele contra guardar a fila no banco ([ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)).
- **E-mail lento.** Em 2020-02-11, Juliana relatou que "o smtp da VPS fica lento de tarde". Como a ata previa o SMTP do provedor, a frase não prova que faltavam recursos na máquina.
- **Disco em 85%.** Marcos avisou em 2020-05-06. Rafael limpou dumps antigos, e em 2020-05-11 o uso estava em 52%.
- **SQS fora da escolha da fila.** Em 2020-02-12, Juliana lembrou que "a gente nem tá na aws", e Rafael respondeu que não abriria conta "só pra ter fila". O combinado foi subir o Redis na própria VPS, e o repositório ganhou uma configuração de worker para ela (`e4cf1d5`).
- **Arquivos presos ao servidor.** Segundo o documento de arquitetura, anexos e sessões ficavam no disco local. O problema só apareceu em 2021-08-10, já na AWS, com uma segunda instância no ar. Nenhuma fonte liga essa forma de guardar à escolha da VPS ([ADR-012](ADR-012-anexos-em-bucket-privado-no-s3.md) e [ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).

**Substituída pela ADR-011, registrada em 2021-06-07.** Nesse dia, Rafael informou no Slack que "a migração da VPS pra AWS terminou na sexta" (2021-06-04) e que "a VPS desliga dia 30". Nenhuma fonte liga os problemas acima à migração nem confirma o desligamento. Os scripts da VPS saíram do repositório em 2021-06-08 (`cad4e26`).

## Needs Input

- **Por que uma VPS, que outras formas de hospedagem foram avaliadas e qual era o provedor?** A ata só diz que Rafael a contratou. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Helena Duarte, CEO, que estava na reunião.
- **Quem fazia os backups do banco, Rafael, o provedor ou os dois?** As fontes divergem, como descrito acima. Perguntar a Rafael Lima ou a Marcos Teixeira, que levantou a questão em 2020.

## Evidências

**Rastros**
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: hospedagem, SMTP, prazo e responsáveis. **Sustenta a data desta ADR.**
- `docs/ARQUITETURA.md`, seções Anexos, Autenticação e Infraestrutura: o que rodava na VPS e o backup pelo provedor. Descreve julho de 2019 e não foi atualizado depois da migração.
- `contexto/slack/arquitetura.md`: MVP no ar (2019-07-01 09:00), SMTP lento (2020-02-11 09:22), banco e SQS (2020-02-12, 10:15 a 10:21), disco e backups (2020-05-06 14:20 a 2020-05-11 09:10), fim da migração (2021-06-07 09:35) e segunda instância (2021-08-10, 09:12 a 10:47).

**Commits e arquivos**
- `fd9a487`, 2019-06-14: primeira versão do documento de arquitetura; revisado em 2019-07-03 (`dd800dc`).
- `48fa4b5`, 2019-06-25: `scripts/deploy.sh` e `scripts/crontab`, removidos em `cad4e26`.
- `ec48c0a`, 2019-07-24: `README.md` passa a indicar o deploy por SSH na VPS.
- `e4cf1d5`, 2020-02-12: `scripts/supervisor/horalis-worker.conf`, worker da fila na VPS, removido em `cad4e26`.
- `cad4e26`, 2021-06-08: remove a pasta de scripts e a seção de deploy do README.
