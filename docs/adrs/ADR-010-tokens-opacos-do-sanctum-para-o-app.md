# ADR-010: Tokens opacos do Sanctum para o app do paciente

- **Status:** Accepted
- **Data:** 2021-02-17
- **Decisores:** Rafael Lima (propôs o Sanctum e fechou a escolha) e Beatriz Nogueira (trouxe o JWT e aceitou a troca); Juliana Prado participou, levantando a revogação
- **Relações:**
  - amended by [ADR-015](ADR-015-schema-unico-com-tenant-id.md)
  - depends on [ADR-009](ADR-009-api-rest-com-versao-na-url.md)
  - relates to [ADR-003](ADR-003-um-schema-por-clinica.md)

## Contexto e problema

Em 2021-02-17, Rafael anunciou que ele e Beatriz tinham fechado o escopo da primeira versão do app do paciente: ver horários livres, marcar, ver os agendamentos e cancelar. O sistema só tinha telas em Blade, com login por e-mail e senha para a equipe da clínica. No mesmo dia, eles combinaram uma API REST em /api/v1 ([ADR-009](ADR-009-api-rest-com-versao-na-url.md)).

Faltava definir como o paciente se autenticaria nela. Beatriz pensava em JWT, e Juliana perguntou o que fazer quando um acesso precisasse ser cortado: "paciente perde o celular, clínica bloqueia o paciente, como derruba o token?".

Os dados de cada clínica ficavam em um schema próprio do PostgreSQL ([ADR-003](ADR-003-um-schema-por-clinica.md)). No dia seguinte, Beatriz levantou outra dúvida: em qual deles ficaria a tabela de tokens, já que "o paciente loga antes de a gente saber a clínica".

## Fatores de decisão

Os dois vêm do Slack de 2021-02-17:

- **Poder revogar um token já emitido.** Levantado por Juliana, com os casos do celular perdido e do paciente bloqueado.
- **Menos dependência de terceiros.** Beatriz aceitou o Sanctum também porque "é oficial do laravel, menos uma dependência de terceiro".

## Opções consideradas

As duas estão no Slack de 2021-02-17:

- **JWT com o pacote tymon/jwt-auth.** Trazida por Beatriz. Para revogar, ela sugeriu uma lista de bloqueio no cache ("blacklist") ou um token curto com refresh.
- **Tokens opacos do Laravel Sanctum, guardados no banco.** Proposta de Rafael. **Escolhida.**

## Decisão

Autenticar o paciente na API com tokens opacos do Laravel Sanctum, guardados no banco, "com um token por dispositivo". O motivo é a revogação. Rafael resumiu: "token opaco guardado no banco, revogar é apagar a linha".

No dia seguinte, 2021-02-18, Rafael respondeu à pergunta de Beatriz sobre o schema e completou a regra:

- a tabela de tokens, `personal_access_tokens`, fica no schema da clínica;
- o app envia o slug da clínica no login e no header `X-Clinica`;
- um middleware aponta o banco para o schema da clínica "antes do sanctum" conferir o token.

**Por que depende da ADR-009:** o token existe para dar acesso às rotas da API do app, definida na mesma conversa. Rafael fechou as duas escolhas em uma só mensagem: "REST, /api/v1, Sanctum com um token por dispositivo".

## Prós e contras das opções

Tudo nesta seção vem do Slack de 2021-02-17.

**JWT com tymon/jwt-auth**
- A favor: Beatriz já o usava no emprego anterior.
- Contra: "jwt stateless é chato de revogar" (Juliana).
- Contra: com a lista de bloqueio ou o refresh, "a gente reinventa sessão em cima de jwt" (Rafael).
- Contra: seria mais uma dependência de terceiro (Beatriz, ao comparar com o Sanctum).

**Tokens opacos do Sanctum**
- A favor: revogar é apagar a linha do token no banco (Rafael).
- A favor: é um pacote oficial do Laravel (Beatriz).
- Contra: Needs Input. A conversa não registra nenhum.

## Divergência entre fontes

**Um token por dispositivo**

- **Slack, 2021-02-17:** Rafael fechou o Sanctum "com um token por dispositivo".
- **Código, desde 2021-03-04 (`e75f608`):** o login aceita um campo `dispositivo` opcional, que só dá nome ao token. Sem ele, o nome é "app". Cada login cria um token novo e não apaga os anteriores, mesmo com nome repetido.

**Adotada:** o Slack para o que foi combinado e o código para o que vigora. A mensagem não explica se a intenção era limitar cada aparelho a um token ou só identificá-lo (Needs Input).

## Consequências

### Positivas

- **Login do app sem pacote de JWT.** O Sanctum foi instalado em 2021-03-02 (`4381c6b`) e o login do paciente entrou em 2021-03-04 (`e75f608`). O Sanctum continua sendo a autenticação da API em `routes/api.php`.

### Negativas

- **A API precisava saber a clínica antes de autenticar.** Com os tokens no schema da clínica, as rotas protegidas passaram a declarar a troca de schema antes do Sanctum, a partir de 2021-03-09 (`c1f87bc`). O app tinha de informar a clínica no login e no header.
- **Os tokens não acompanharam a unificação dos schemas.** O comando de cópia, de 2022-06-14 (`f60eb60`), avisava: "Os tokens do app não são copiados: os pacientes vão precisar entrar de novo". Nenhuma fonte registra como foi.

**A revogação não aparece no código.** Ela motivou a escolha, mas a busca em `app`, `routes`, `database` e `tests`, na versão atual e no histórico, não encontrou rota, comando ou consulta que apague tokens. O único logout é o do painel da equipe (Needs Input).

**Os tokens não expiram.** O `config/sanctum.php` traz a expiração nula desde a instalação (`4381c6b`), e o login não define validade. A coluna `expires_at`, criada em 2023-07-11 no upgrade para o Laravel 10 (`40d1dc9`), não é preenchida pelo login. Nenhuma fonte diz se isso foi escolha (Needs Input).

**Emendada pela ADR-015 em 2022-05-20.** O app continua com tokens do Sanctum e continua enviando o slug da clínica no login. O que mudou foi a regra de 2021-02-18: a tabela de tokens foi para o schema único (`08fab1a`, 2022-06-09) e, depois do login, a clínica passou a vir do dono do token, e não mais do `X-Clinica` (`9356b12`, 2022-07-12).

## Needs Input

- **Tokens são revogados de outra forma, por exemplo direto no banco?** O repositório não tem código para isso, e nenhum rastro relata um caso de celular perdido ou paciente bloqueado. Perguntar a Beatriz Nogueira, autora do login do app, ou a Thiago Fonseca, que cuida da infraestrutura.
- **Não expirar foi uma escolha?** A conversa de 2021 só cita prazo ao falar de JWT, no "token curto com refresh". Perguntar a Beatriz Nogueira, que instalou e configurou o Sanctum.
- **"Um token por dispositivo" queria dizer um único token ativo por aparelho ou só um nome para cada um?** Perguntar a Rafael Lima, autor da frase, que deixou a empresa em 2024-06-28, ou a Beatriz Nogueira, que a implementou.
- **Que desvantagens do Sanctum foram consideradas?** O Slack só traz os motivos a favor. Perguntar a Rafael Lima ou a Beatriz Nogueira.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: JWT, revogação e escolha do Sanctum (2021-02-17, 10:20 a 10:30). **Sustenta a data desta ADR.** No mesmo arquivo, escopo do app (2021-02-17, 10:00 a 10:03) e schema dos tokens com `X-Clinica` (2021-02-18, 15:12 e 15:20).
- `docs/ARQUITETURA.md`: login por e-mail e senha, só para a equipe da clínica.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`: na API, a clínica passa a ser identificada pelo token.
- `contexto/slack/geral.md`: saída de Rafael (2024-06-28 16:50).

**Commits e arquivos**
- `4381c6b`, 2021-03-02: instala o Sanctum, com `config/sanctum.php` e a tabela de tokens em `database/migrations/tenant/2019_12_14_000001_create_personal_access_tokens_table.php`.
- `e75f608`, 2021-03-04: `app/Http/Controllers/Api/V1/AuthController.php` e leitura do `X-Clinica` em `app/Http/Middleware/DefinirSchemaTenant.php`, removido em 2022-06-28 (`827b1b7`).
- `c1f87bc`, 2021-03-09: primeira rota protegida da v1, em `routes/api.php`.
- `08fab1a`, 2022-06-09: a migration dos tokens vai para `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`.
- `f60eb60`, 2022-06-14: `app/Console/Commands/UnificarSchemas.php`, removido em 2022-08-09 (`d7a7363`).
- `9356b12`, 2022-07-12: `routes/api.php` deixa de usar o `X-Clinica`; remove `app/Http/Middleware/IdentificarTenantPorCabecalho.php`.
- `40d1dc9`, 2023-07-11: `database/migrations/2023_07_11_140500_add_expires_at_to_personal_access_tokens_table.php`.
