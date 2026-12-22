# ADR-003: Um schema do PostgreSQL por clínica

- **Status:** Superseded
- **Data:** 2019-04-02
- **Decisores:** Helena Duarte, Rafael Lima e Juliana Prado (participantes do kickoff; a ata não diz quem propôs o mecanismo). O Dr. Otávio, advogado da empresa, não participou: Helena levou a orientação dele
- **Relações:**
  - superseded by [ADR-015](ADR-015-schema-unico-com-tenant-id.md)
  - depends on [ADR-001](ADR-001-postgresql-como-banco-de-dados.md)

## Contexto e problema

O Horalis nasce para atender várias clínicas no mesmo sistema, começando por três parceiras, com produção prevista para julho de 2019. Ele vai guardar dados de saúde de pacientes, que a LGPD trata como dados sensíveis.

No kickoff técnico de 2019-04-02, Helena levou a orientação do advogado: os dados de cada clínica devem ficar isolados "da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma clínica para outra". Faltava decidir como separar esses dados no banco.

## Fatores de decisão

Os dois vêm da ata de 2019-04-02:

- **Isolamento mais forte que for viável.** Recomendação do advogado, por se tratar de dados sensíveis.
- **Proteção contra erro de programação.** Uma consulta sem filtro não pode mostrar dados de outra clínica.

## Opções consideradas

As duas estão na ata de 2019-04-02, que não diz quem trouxe cada uma:

- **(a)** Banco único, com uma coluna `clinica_id` em cada tabela e filtro nas consultas.
- **(b)** Um schema por clínica, com as mesmas tabelas em cada um. **Escolhida.**

## Decisão

Dar a cada clínica o seu próprio schema dentro do mesmo banco, com o nome `clinica_<slug>` e as mesmas tabelas. O motivo registrado na ata é o isolamento: "Com schemas separados, uma consulta esquecida não enxerga outra clínica".

A ata define também:

- a aplicação identifica a clínica pelo usuário logado e aponta para o schema certo em cada requisição;
- Rafael fica responsável por um jeito de rodar as migrations em todos os schemas e de criar o schema de cada clínica nova.

**Por que depende da ADR-001:** a separação usa os schemas do PostgreSQL, que a mesma ata já dava como configurado. A troca de clínica é feita pelo `search_path` da conexão (`7a4da6a`).

## Prós e contras das opções

Tudo nesta seção vem da ata de 2019-04-02.

**(a) Banco único com `clinica_id`**
- A favor: Needs Input.
- Contra: risco de vazamento entre clínicas, porque "basta uma consulta sem o filtro para mostrar dados de outra clínica".

**(b) Um schema por clínica**
- A favor: uma consulta esquecida não alcança os dados de outra clínica.
- Contra: exige um jeito próprio de migrar todos os schemas e de criar o de cada clínica nova, como Rafael observou.

## Divergência entre fontes

**O que o advogado orientou:**

- **Ata, 2019-04-02:** ele recomendou um princípio, isolar da forma mais forte que for viável. O schema por clínica aparece em seguida, como decisão da reunião.
- **`docs/ARQUITETURA.md`, 2019-06-14 (`fd9a487`):** depois de descrever o isolamento por schema, diz "Essa foi a orientação do advogado da empresa", como se ele tivesse indicado o próprio mecanismo.

**Adotada: a ata.** Ela é do dia da decisão e separa a recomendação da escolha técnica. O documento de arquitetura foi escrito dois meses depois e não faz essa separação.

## Consequências

### Positivas

- **Troca de schema e comando de migration entregues no prazo da ata.** A troca de schema por requisição entrou em 2019-05-08 (`7a4da6a`) e o `tenants:migrate`, em 2019-05-10 (`797ec44`), data-limite da ata. Em 2019-05-14, Juliana relatou no Slack ter testado com dois schemas.
- **Proteção reconhecida pela DPO.** Em 2022-05-03, Paula Mendes escreveu que a separação dava "de graça" um nível de proteção que mudaria se os dados fossem unificados.

### Negativas

- **Tabelas técnicas sem lugar óbvio.** Em 2020-02-12, a dúvida sobre "em qual schema essa tabela ficaria" pesou contra guardar a fila no banco, somada à carga no Postgres, o primeiro argumento de Rafael ([ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)). Em 2021-02-18, a mesma pergunta surgiu para a tabela de tokens do app, e o app passou a informar a clínica no login e em um header ([ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md)).
- **Tempo de migration crescente.** Segundo o postmortem de 2022-04-14, uma migration parecida com a do incidente levava uns 10 minutos em 2020, com cerca de 60 clínicas, "e ninguém percebeu a curva".
- **Incidente de 2022-04-12.** Uma coluna nova precisou passar por 380 schemas, em sequência, e levou cerca de 5h30. O código novo já estava no ar, e as clínicas ainda não migradas receberam erro 500 no painel e no app. O postmortem aponta três fatores: a migration por schema, o código publicado antes dela e a release em horário comercial. Também registra que não houve perda nem vazamento de dados, sem dizer por quê.

**Substituída pela ADR-015 em 2022-05-20.** A reunião que avaliou o modelo depois do incidente escolheu um schema único com `tenant_id`. A troca de schema e o `tenants:migrate` foram removidos em 2022-06-28 (`827b1b7`), e hoje o modelo só existe no histórico.

## Needs Input

- **Por que não um banco por clínica já em 2019?** A orientação era isolar da forma mais forte que fosse viável, mas a ata do kickoff não cita essa opção. Ela só aparece na ata de 2022-05-20. Perguntar a Rafael Lima, responsável pelo isolamento, que deixou a empresa em 2024-06-28, ou a Helena Duarte, que participou do kickoff.
- **Que vantagem o time via no banco único com `clinica_id`?** A ata só registra o risco. Perguntar a Rafael Lima ou a Juliana Prado, que redigiu a ata e deixou a empresa em 2023-12-19; entre os participantes sem saída registrada, resta Helena Duarte.
- **O advogado chegou a avaliar o schema por clínica?** As fontes só trazem a orientação dele por intermédio de outras pessoas. Perguntar a Helena Duarte, que fazia o contato com ele.

## Evidências

**Rastros**
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: orientação do advogado, opções, motivo e responsáveis. **Sustenta a data desta ADR.**
- `docs/ARQUITETURA.md`: descrição do modelo; a frase sobre o advogado está desde a primeira versão (`fd9a487`, 2019-06-14).
- `contexto/slack/arquitetura.md`: teste com dois schemas (2019-05-14 10:07), tabela da fila (2020-02-12 10:16) e tabela de tokens (2021-02-18, 15:12 e 15:20).
- `docs/postmortems/2022-04-12-deploy-travado.md`: incidente, causa raiz e comparação com 2020.
- `contexto/emails/2022-05-03-dpo-criptografia.md`: avaliação da DPO sobre a separação.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`: substituição do modelo.
- `contexto/slack/geral.md`: saídas de Juliana (2023-12-19) e de Rafael (2024-06-28).

**Commits e arquivos**

Os arquivos PHP abaixo, exceto a migration e `app/Models/Tenant.php`, foram removidos em `827b1b7`, de 2022-06-28. A pasta `database/migrations/tenant` deixou de existir em `08fab1a`, de 2022-06-09.

- `3b304c1`, 2019-05-06: cadastro das clínicas, em `app/Models/Tenant.php` e `database/migrations/2019_05_06_140000_create_tenants_table.php`, e primeira versão de `app/Tenancy/GerenciadorSchemas.php`, ainda sem trocar de schema.
- `7a4da6a`, 2019-05-08: `app/Http/Middleware/DefinirSchemaTenant.php` e troca efetiva do schema; as tabelas da clínica vão para `database/migrations/tenant`.
- `797ec44`, 2019-05-10: `app/Console/Commands/TenantsMigrate.php`.
- `47031f4`, 2019-05-17: `app/Console/Commands/CriarTenant.php`, que cria a clínica com o schema dela.
