# ADR-009: API REST com versão na URL

- **Status:** Accepted
- **Data:** 2021-02-17
- **Decisores:** Beatriz Nogueira (autora da proposta) e Rafael Lima (aprovou e fechou); Marcos Teixeira (participou e questionou)
- **Relações:**
  - relates to [ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md)

## Contexto e problema

Em fevereiro de 2021, Rafael e Beatriz fecharam o escopo da primeira versão do app do paciente: ver horários livres, marcar, ver os agendamentos e cancelar. O Horalis só tinha telas em Blade, renderizadas no servidor ([ADR-002](ADR-002-monolito-laravel-com-telas-em-blade.md)). Beatriz avisou no Slack: "vou precisar de uma API".

O app seria distribuído por loja, o que trazia um problema que o painel não tinha. Nas palavras dela, "app de loja não dá pra forçar atualização, tem paciente que vai ficar meses com a versão velha instalada". Era preciso definir o estilo da API e como mudá-la sem parar os apps já instalados.

## Fatores de decisão

Todos vêm da conversa no Slack de 2021-02-17:

- **Versões antigas do app em uso por meses.** Beatriz concluiu daí que "a gente não pode quebrar contrato".
- **Versão fácil de enxergar no log e de rotear.** Argumento de Beatriz ao comparar URL e header.
- **Pouco trabalho no app.** Com a versão na URL, "no app é só a base url", segundo Beatriz.

## Opções consideradas

A conversa de 2021-02-17 só compara onde colocar a versão:

- **Versão na URL**, em /api/v1. Proposta de Beatriz. **Escolhida.**
- **Versão no header.** Levantada por Marcos.

REST já veio na proposta de Beatriz, e nenhum outro estilo de API foi discutido ali (Needs Input).

## Decisão

Expor ao app do paciente uma API REST com a versão no caminho, começando em /api/v1. Rafael aprovou com "vai de URL. simples". A API fica no mesmo monólito, em `routes/api.php`, como Rafael definiu na mesma conversa.

A regra de evolução combinada foi não quebrar o contrato da versão publicada: "se mudar muito, vira /api/v2 e a v1 continua viva até o pessoal atualizar".

A autenticação foi fechada na mesma mensagem e está na [ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md).

## Prós e contras das opções

Tudo nesta seção vem do Slack de 2021-02-17.

**Versão na URL**
- A favor: "é mais fácil de enxergar no log e de rotear" (Beatriz).
- A favor: no app, basta configurar a URL base (Beatriz).
- Contra: Beatriz admitiu que o header "até seria" mais correto.

**Versão no header**
- A favor: para Marcos, seria mais "correto". Ele não explicou em quê.
- Contra: na comparação de Beatriz, perde para a URL no log e no roteamento.

## Divergência entre fontes

- **`docs/ARQUITETURA.md`, 2019:** lista como próximo passo um "App do paciente em React Native, consumindo uma API GraphQL".
- **Slack, 2021-02-17:** Rafael encerra com "fechado: REST, /api/v1". O plano de 2019 não é citado.

**Adotada: a conversa de 2021.** Ela registra a decisão, e o código a confirma: as rotas criadas a partir de 2021-03-04 (`e75f608`) são REST, sob o prefixo v1. O documento de 2019 descrevia um plano, e seu texto não foi atualizado depois de 2019-07-03 (`dd800dc`). Por isso GraphQL não aparece entre as opções avaliadas.

## Consequências

### Positivas

- **API do app no ar em cinco semanas.** Em 2021-03-24, Beatriz informou no Slack: "/api/v1 em produção". Os endpoints do escopo entraram entre 2021-03-09 e 2021-03-17 (`c1f87bc`, `5d1b376`, `b267361`).
- **A v2 não foi necessária até 2023-08-01.** Nessa data, Beatriz registrou: "o app 3.0 continua usando /api/v1, não precisou de v2". O repositório atual também só tem rotas v1.

### Negativas

- **O app falhou junto com o painel em 2022-04-12.** O postmortem registra erro 500 no painel e, no app, em GET /api/v1/agendamentos e na marcação, para as clínicas ainda não migradas. O postmortem atribui a falha à migration por schema, à ordem e ao horário do deploy, não ao formato da API.
- **Desvantagens da versão na URL:** Needs Input. Nenhuma fonte relata uma.

**Mudanças dentro da v1.** O contrato recebeu alterações sem trocar de versão. A lista de agendamentos passou a ser paginada em 2021-07-13 (`1cd87ff`). Em 2021-10-05, a resposta de agendamentos trocou os campos profissional_id e servico_id por objetos com os dados do profissional e do serviço (`5da94bb`). O código de erro mudou de 422 para 409 em horário ocupado, em 2021-04-06 (`7be0a67`), e de 403 para 404 ao cancelar agendamento de outro paciente, em 2024-10-08 (`c982411`). Nenhuma fonte relata efeito em apps já instalados.

## Needs Input

- **Por que REST, e não o GraphQL planejado em 2019?** O plano não foi citado em 2021, e nenhuma fonte registra o abandono. Perguntar a Beatriz Nogueira, autora da proposta, ou a Rafael Lima, autor do documento de 2019, que deixou a empresa em 2024-06-28.
- **Até quando uma versão antiga fica viva?** O combinado diz só "até o pessoal atualizar", sem prazo nem forma de medir. Perguntar a Beatriz Nogueira.
- **O que conta como "mudar muito" a ponto de exigir uma v2?** Nenhuma fonte disponível traz o critério, e as mudanças acima ficaram na v1. Beatriz citou um rascunho do contrato no Postman, que não está entre os rastros. Perguntar a Beatriz Nogueira.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: proposta, alternativa e fechamento (2021-02-17, 10:00 a 10:30), que **sustentam a data desta ADR**; rascunho no Postman (2021-02-22 11:00); API em produção (2021-03-24 10:05); app 3.0 na v1 (2023-08-01 14:30).
- `docs/ARQUITETURA.md`: plano de GraphQL, presente desde a primeira versão (`fd9a487`, 2019-06-14).
- `docs/postmortems/2022-04-12-deploy-travado.md`: erro 500 no app.
- `contexto/slack/geral.md`: saída de Rafael (2024-06-28 16:50).

**Commits e arquivos**
- `e75f608`, 2021-03-04: prefixo v1 e rota de login, em `routes/api.php`.
- `c1f87bc`, 2021-03-09, `5d1b376`, 2021-03-11, e `b267361`, 2021-03-17: horários livres, listar e marcar, e cancelar, em `app/Http/Controllers/Api/V1/HorarioController.php` e `app/Http/Controllers/Api/V1/AgendamentoController.php`.
- `7be0a67`, 2021-04-06, `1cd87ff`, 2021-07-13, e `c982411`, 2024-10-08: resposta 409, paginação e resposta 404, no mesmo controller de agendamentos.
- `5da94bb`, 2021-10-05: dados do profissional e do serviço na resposta, em `app/Http/Resources/AgendamentoResource.php`.
