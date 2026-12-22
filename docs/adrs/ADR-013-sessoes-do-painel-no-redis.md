# ADR-013: Sessões do painel no Redis

- **Status:** Accepted
- **Data:** 2021-08-10
- **Decisores:** Rafael Lima (decidiu); Juliana Prado (apontou a causa); Thiago Fonseca (trouxe a reclamação e implementou)
- **Relações:**
  - depends on [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)
  - depends on [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)

## Contexto e problema

A equipe da clínica entra no painel com e-mail e senha, e o login fica guardado em uma sessão. Desde o projeto inicial (`c5c258b`), a sessão era um arquivo no disco do servidor, em storage/framework/sessions. O documento de arquitetura de 2019 chama essa forma de "a padrão do Laravel".

No fim do dia 2021-08-09, Thiago subiu uma segunda instância da aplicação atrás do balanceador. No dia seguinte, enquanto o time investigava anexos que davam 404, ele lembrou de "outra reclamação de hoje: gente sendo deslogada do nada". Juliana explicou: "sessão também tá em arquivo, storage/framework/sessions. trocou de instância, perdeu a sessão".

Rafael mandou tirar a segunda instância "por enquanto", e Thiago confirmou: "voltamos pra uma até resolver". Para voltar a ter duas, o login não podia mais depender do disco de uma delas.

## Fatores de decisão

Os dois vêm do Slack de 2021-08-10:

- **Trocar de instância não pode derrubar o login.** É a causa apontada por Juliana.
- **Aproveitar o que já existia.** Rafael se refere ao Redis "que a gente já tem no ElastiCache" e à "conexão que já existe".

## Opções consideradas

- **Sessões no Redis já existente.** Trazida por Rafael. **Escolhida.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Tirar o estado de login de dentro da instância e guardá-lo no Redis, compartilhado por todas. Rafael decidiu no Slack, logo depois de definir o destino dos anexos: "e no mesmo movimento a sessão vai pro Redis, que a gente já tem no ElastiCache". Sobre a execução, disse: "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe".

**Depende da ADR-006**, de 2020-02-12, que trouxe o Redis para o sistema, como fila dos lembretes.

**Depende da ADR-011**, registrada em 2021-06-07, que levou a produção para a AWS, onde o Redis passou a ser o ElastiCache.

O "mesmo movimento" inclui os anexos, que tinham a mesma causa e foram para outro destino. Essa decisão está na [ADR-012](ADR-012-anexos-em-bucket-privado-no-s3.md).

## Prós e contras das opções

**Sessões no Redis já existente**
- A favor: usa um serviço e uma conexão que já existiam, e a mudança seria "só" de configuração (Rafael, Slack, 2021-08-10).
- Contra: Needs Input. Ninguém levantou desvantagem na conversa.

## Divergência entre fontes

### O cache mudou junto com a sessão

- **Slack, 2021-08-10:** a mudança "é só SESSION_DRIVER=redis". O cache não é citado.
- **Commit, 2021-08-17 (`4e96d46`):** a mensagem fala só em "sessões no redis", mas o diff troca de arquivo para Redis o padrão da sessão e também o do cache.
- **Postmortem, 2022-04-14:** descreve o ElastiCache "para fila e sessões", sem o cache.
- **README, 2025-09-16 (`dafd64b`):** descrevia o Redis do ambiente de desenvolvimento como "filas, cache e sessão". O arquivo foi substituído depois.

**Adotado: o código**, porque mostra o que mudou de fato no repositório. A decisão registrada continua sendo só a da sessão. Nenhuma fonte confirma onde fica o cache em produção.

O cache guarda a trava contra lembretes duplicados da ADR-006 (`8142e75`), que passou a usar o Redis por padrão. Nenhuma fonte diz se esse foi o motivo da troca (Needs Input).

## Consequências

### Positivas

- **Duas instâncias de volta.** Em 2021-08-18, Thiago avisou: "sessão no redis, duas instâncias de volta no balanceador". O aviso inclui a cópia dos anexos, também necessária para a volta. O postmortem de 2022-04-14 ainda descreve duas instâncias.

### Negativas

- **O painel passou a precisar do Redis para manter o login.** É efeito do próprio diff de `4e96d46`: o Redis virou o padrão da sessão, que antes só usava o disco. Nenhuma fonte consultada relata problema por isso.
- **O documento de arquitetura ficou desatualizado.** `docs/ARQUITETURA.md` ainda diz que a sessão fica em arquivo. A última revisão é de 2019-07-03 (`dd800dc`).

**Limite da evidência.** Nenhuma fonte registra um teste da sessão: o que Marcos descreveu em 2021-08-18, "alternando instância", foi de upload e download. Também não há nova reclamação de login perdido, mas o canal #geral só foi exportado a partir de 2022.

## Needs Input

- **Que outras formas de resolver a perda de sessão foram avaliadas, e que desvantagens o time via no Redis?** No Slack, a decisão veio 19 minutos depois do diagnóstico, sem comparação. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Thiago Fonseca, que implementou.
- **Por que o cache foi para o Redis no mesmo commit?** Não estava no combinado, e a mensagem do commit não explica. Perguntar a Thiago Fonseca, autor do commit.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: segunda instância, diagnóstico e decisão (2021-08-10, 09:12 a 11:13), **que sustentam a data desta ADR**; volta das duas instâncias e teste dos anexos (2021-08-18, 08:50 e 10:02); ElastiCache (2021-06-07 09:35); saída de Rafael (2024-06-28 17:00).
- `docs/ARQUITETURA.md`, seção Autenticação: login do painel e sessão em arquivo.
- `docs/postmortems/2022-04-12-deploy-travado.md`, seção Contexto da infraestrutura: duas instâncias e uso do ElastiCache.

**Commits e arquivos**
- `c5c258b`, 2019-04-01: projeto inicial, com a sessão em arquivo em `config/session.php`.
- `4e96d46`, 2021-08-17: Redis como padrão em `config/session.php`, `config/cache.php` e `.env.example`. A configuração continua assim no código atual.
- `8142e75`, 2020-02-27: trava no cache, em `app/Console/Commands/EnfileirarLembretes.php`.
- `dafd64b`, 2025-09-16: `README.md` listava os usos do Redis no ambiente de desenvolvimento.
