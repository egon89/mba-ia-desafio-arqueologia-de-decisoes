# ADR-001: PostgreSQL como banco de dados

- **Status:** Accepted
- **Data:** 2019-04-01
- **Decisores:** Rafael Lima (as fontes mostram que ele configurou o banco; não registram quem o escolheu)
- **Relações:**
  - relates to [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)

## Contexto e problema

Em abril de 2019, o Horalis começava do zero. O MVP combinado com três clínicas parceiras tinha agenda, cadastro de pacientes, marcação pela recepção, lembrete por e-mail e um relatório mensal, com prazo de três meses. O sistema precisava de um banco para guardar esses dados.

O commit inicial do repositório, de Rafael, em 2019-04-01 (`c5c258b`), já trazia o PostgreSQL configurado. No dia seguinte, a ata do kickoff técnico registrou o banco em uma linha, entre os "outros pontos de stack": "Banco: Postgres (o Rafael já deixou configurado)". A mesma ata deixou servidor e banco sob responsabilidade dele.

## Fatores de decisão

Nenhum foi registrado (Needs Input). A ata traz os motivos da escolha de PHP com Laravel, mas não os do banco.

## Opções consideradas

- **PostgreSQL.** Já configurado por Rafael antes do kickoff. **Adotada.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Usar o PostgreSQL como banco de dados do Horalis. No commit inicial, ele é a conexão padrão da aplicação e o banco do ambiente de desenvolvimento, na versão 11.

A data desta ADR é a desse commit, e não a da ata, porque a ata trata o banco como algo já configurado.

## Prós e contras das opções

**PostgreSQL**
- A favor: Needs Input.
- Contra: Needs Input.

## Consequências

### Positivas

- **O banco sustentou o isolamento entre clínicas adotado em 2019.** A separação em um schema por clínica, decidida no kickoff ([ADR-003](ADR-003-um-schema-por-clinica.md)), foi implementada em 2019-05-08 com schemas do PostgreSQL e a troca do `search_path` (`7a4da6a`). Nenhuma fonte diz que o banco foi escolhido por isso.
- **A hospedagem mudou sem trocar de tecnologia.** O PostgreSQL rodava na VPS, junto com a aplicação (`docs/ARQUITETURA.md`, 2019-06-14). Em 2021-06-07, Rafael informou no Slack que a migração para a AWS tinha terminado, com o banco no RDS ([ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)). O postmortem de 2022-04-14 confirma: "Postgres gerenciado na AWS (RDS), uma instância".

### Negativas

- **O banco já ficava apertado na VPS, e isso pesou na escolha da fila.** Em 2020-02-12, Rafael recusou no Slack guardar a fila de jobs no banco. O primeiro motivo foi a carga: "isso pesaria no Postgres, que já fica apertado na VPS de tarde". A fila foi para o Redis ([ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)).

## Needs Input

- **Por que o PostgreSQL foi escolhido, e que alternativas foram avaliadas?** O commit inicial e a ata mostram o banco já configurado, sem motivo nem comparação. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Helena Duarte, CEO, que participou do kickoff.
- **Que versão do PostgreSQL roda em produção?** O `docker-compose.yml` mostra a versão 16, mas descreve só o ambiente de desenvolvimento. No Slack, em 2024-02-07, Thiago anunciou uma "atualização do RDS", sem dizer a versão. Perguntar a Thiago Fonseca, responsável pela infraestrutura.

## Evidências

**Rastros**
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: seção 2, banco já configurado; seção 4, responsabilidade de Rafael.
- `contexto/slack/arquitetura.md`: banco apertado na VPS (2020-02-12 10:15), ida para o RDS (2021-06-07 09:35) e atualização do RDS (2024-02-07 09:40).
- `contexto/slack/geral.md`: saída de Rafael (2024-06-28 16:50).
- `docs/postmortems/2022-04-12-deploy-travado.md`: PostgreSQL no RDS, em uma instância.

**Commits e arquivos**
- `c5c258b`, 2019-04-01: `config/database.php`, `.env.example`, `docker-compose.yml` e `docker/Dockerfile` com o PostgreSQL. **Sustenta a data desta ADR.**
- `7a4da6a`, 2019-05-08: troca do `search_path` em `app/Tenancy/GerenciadorSchemas.php`, arquivo removido em 2022-06-28 (`827b1b7`).
- `fd9a487`, 2019-06-14: `docs/ARQUITETURA.md`, com o PostgreSQL na VPS.
- `989d7cc`, 2025-11-18: última mudança da imagem do PostgreSQL no `docker-compose.yml`.
