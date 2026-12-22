# Plano de execução: Arqueologia de Decisões

O estado de cada etapa fica em `CONTROLE.md`. Este arquivo diz **o que fazer e como**; mude-o só quando uma regra mudar.

## 1. Onde fica cada coisa

| Caminho (a partir da pasta-mãe) | Papel |
|---|---|
| `challenge.html` | Enunciado. É a autoridade em caso de dúvida. |
| `mba-ia-desafio-arqueologia-de-decisoes/` | O fork (`FORK`). É o que será entregue. |
| `execucao/` | Controle, dossiês, relatórios e ferramentas. **Fica fora do fork.** |
| `.claude/agents/`, `.claude/commands/` | Workers, validadores e o comando `/desafio`. |
| `claude-mkt-place/` | Plugins do curso. Não são usados. O `adrs-management` está instalado no projeto, mas nenhuma etapa o chama. Os agentes do desafio são nossos e adaptam regras de formato dos agentes `adr-generator`, `c4-diagram-generator` e `mermaid-diagram-generator`. |

No fork só mudam `docs/adrs/`, `docs/HLD.md`, `docs/c4/` e `README.md`. Commit do base: `683762f`.

## 2. Papéis

| Papel | Quem | Faz | Não faz |
|---|---|---|---|
| Orquestrador | sessão principal, via `/desafio` | lê o controle, despacha workers, pede confirmação, atualiza controle e diário | aprovar o próprio trabalho |
| Worker | `arqueologo` | investiga um recorte das fontes e escreve um dossiê | escrever ADR |
| Worker | `redator-adr` | escreve uma ADR a partir do dossiê | decidir que uma ADR existe |
| Worker | `redator-arquitetura` | escreve HLD e C4 a partir do HEAD | usar documento antigo como prova do presente |
| Validador | `validador-fatos` | tenta refutar cada afirmação contra as fontes | corrigir arquivos |
| Validador | `execucao/validar.py` | confere os critérios mecânicos do enunciado | julgar conteúdo |
| Usuário | quem pede o trabalho | aprova os portões, confere amostras, decide casos duvidosos | |

Ciclo de cada etapa:

```
worker termina -> validar.py -> usuário confirma -> validador -> correções -> usuário aprova -> commit -> CONTROLE.md
```

São no máximo 2 rodadas de correção por etapa. Se ainda houver divergência, ela vai para o usuário decidir.

## 3. Fontes

As fontes de fato são o código, o histórico do git e os rastros.

## 4. Etapas

### Etapa 0. Preparação
- Reabra o Claude Code **na pasta-mãe**, para carregar `/desafio` e os agentes.
- Rode `python3 execucao/validar.py`. No início só o bloco `base` deve passar.
- Opcional: suba a aplicação com Docker para confirmar comportamentos. O `.env` é ignorado pelo git.

### Etapa 1. Arqueologia (4 workers em paralelo)
| Dossiê | Recorte |
|---|---|
| `dossies/A-fundacao-e-tenancy.md` | stack de 2019, PostgreSQL, schema por clínica, postmortem, criptografia, `tenant_id` |
| `dossies/B-lembretes.md` | envio síncrono, fila, canais, Twilio, WhatsApp, remoção do e-mail, timeouts |
| `dossies/C-api-e-infra.md` | API v1, Sanctum, VPS, AWS, balanceador, S3, sessões, scheduler |
| `dossies/D-estado-atual.md` | inventário do HEAD para HLD e C4, com arquivo e linha |

Os dossiês A a C também listam os candidatos **descartados** do recorte.
**Parte do usuário:** escolha 3 afirmações por dossiê e confira com `git show <hash>`.

### Etapa 2. Catálogo de decisões (PORTÃO PRINCIPAL)
O orquestrador consolida os dossiês em `execucao/CATALOGO.md`: decisão, data, hash, rastro, status, relações, Needs Input, divergências e descartados com os 3 Es.
**Parte do usuário:** aprovar a lista. Nenhuma ADR é escrita antes disso, porque uma ADR sobre caso indevido reprova o critério.

### Etapa 3. ADRs
- **3.1 Piloto:** uma ADR (sugestão: schema único com `tenant_id`, a mais difícil). Valide e ajuste o formato.
- **3.2 Lotes:** as demais, em grupos de 4 a 5, um `redator-adr` por ADR.
- **3.3 Relações:** uma única passagem, sem paralelismo, para fechar os pares nas duas pontas.

### Etapa 4. Índice (`docs/adrs/README.md`)
Tabela completa, linha do tempo, Mermaid com as mesmas relações dos metadados e ao menos 4 descartados com evidência e 3 Es. Confira o Mermaid renderizado no GitHub.
Regras do Mermaid: um só grafo, `flowchart`, uma relação por linha no formato `ADR015 -->|supersedes| ADR003`, rótulos entre aspas e curtos, sem parênteses, chaves ou código fora das aspas.

### Etapa 5. HLD (`docs/HLD.md`)
Dez seções obrigatórias, a partir do dossiê D. O validador relê tudo contra o HEAD. Só links para ADRs vigentes ao descrever o presente.

### Etapa 6. C4 (`docs/c4/horalis-c1.puml`, `-c2`, `-c3`)
Nesta ordem, rodando o `-checkonly` já no C1. Os três precisam mostrar o mesmo sistema do HLD.

O `redator-arquitetura` escreve os `.puml` como texto; não há plugin envolvido. O `ferramentas/plantuml.jar` compila e gera as imagens, que ficam fora da `main`:

```
java -Djava.awt.headless=true -jar execucao/ferramentas/plantuml.jar -tpng -o "$PWD/execucao/renderizados" "mba-ia-desafio-arqueologia-de-decisoes/docs/c4/*.puml"
```

**Parte do usuário:** abrir os três PNGs e conferir a legibilidade. O `-checkonly` só garante que compilam.

### Etapa 7. README da raiz
Sai do `DIARIO.md`: ferramentas, ordem do trabalho, prompts reais, erros reais da IA e navegação. **Parte do usuário:** revisar com atenção, porque é a história do usuário.

### Etapa 8. Validação final e entrega
1. `validador-fatos` em tudo, como avaliador, sem ver relatórios anteriores.
2. Clone novo do fork e nova rodada: `python3 execucao/validar.py --repo <clone>`.
3. Push na `main` (sem force) e conferência no GitHub, com autorização do usuário.

## 5. Contrato de formato das ADRs

```markdown
# ADR-NNN: Título

- **Status:** Accepted
- **Data:** AAAA-MM-DD
- **Decisores:** nomes que as fontes sustentam
- **Relações:**
  - supersedes [ADR-003](ADR-003-....md)

## Contexto e problema
## Fatores de decisão
## Opções consideradas
## Decisão
## Prós e contras das opções
## Divergência entre fontes      (só quando houver)
## Consequências
### Positivas
### Negativas
## Needs Input                   (só quando houver)
## Evidências
```

- Status e termos de relação em inglês, exatamente como no enunciado. `Needs Input` também não se traduz.
- Pares obrigatórios: `supersedes`/`superseded by` e `amends`/`amended by`. `depends on` e `relates to` podem ficar em uma ponta.
- A data é a de um commit ou rastro citado na própria ADR.
- **Crases:** hashes, caminhos completos que existem no histórico e identificadores sem barra nem extensão (`tenant_id`, `DB::table`, `X-Clinica`, `tenants:migrate`). Ficam **sem** crases: rotas, pacotes, imagens, chaves do S3, nome de arquivo sem pasta, .env e storage/app/anexos, porque o avaliador pode tratá-los como caminho. Links sempre relativos.
- Consequência observada nas fontes é fato. Se a fonte não diz, é Needs Input.
- `Fatores de decisão` e `Prós e contras das opções` vêm do modelo MADR do curso. Só entra o que uma fonte diz, com a origem; o que faltar é Needs Input. Nunca complete com conhecimento geral sobre a tecnologia.
- Opinião e risco vão para o HLD, nunca para a ADR.

Preenchimento, definido com a piloto (ADR-015):

- **Relações:** sem relação, só "nenhuma". Cada `amends` e `depends on` ganha uma frase em negrito na Decisão, e cada `superseded by` e `amended by`, uma em Consequências, com a data.
- **Decisores:** separar quem propôs ou decidiu de quem só participou, quando a fonte permitir.
- **Opções consideradas:** uma linha por opção, com quem a trouxe. O motivo da rejeição fica só em Prós e contras.
- **Sem alternativa nas fontes** (001, 004, 005, 011, 012, 013): as duas seções trazem só a opção adotada e dizem que nenhuma outra foi registrada. A pergunta completa aparece uma vez, em Needs Input.
- **Divergência entre fontes:** vem logo após os prós e contras, porque explica a fonte adotada na Decisão. O que o código fez diferente do combinado também fica aqui, sem repetir em Consequências.
- **Needs Input:** a pergunta em negrito, o que já se sabe e a quem perguntar. Se a pessoa saiu da empresa, indicar também alguém sem saída registrada. No texto, só a marca curta no ponto da lacuna.
- **Evidências:** grupos Rastros e Commits e arquivos, indicando qual deles sustenta a data da ADR. No corpo, a fonte aparece por nome curto e data. Para arquivo que não existe mais, citar o commit que o removeu.
- **Erros da piloto a não repetir:** aviso ou plano escrito como fato ocorrido; condição que parece cumprida sem prova; negativa mais ampla ou mais restrita do que a busca feita. Do lote 1: data da decisão confundida com a do deploy ou do commit; condição para rever contada como vantagem; lista vazia de prós ou contras sem a marca Needs Input; a substituição escrita como item de Negativas, quando é um parágrafo próprio depois das listas. Do lote 2: commit resumido pela mensagem, sem ler o que o diff remove; citação que parece ser de outra pessoa; negativa vazia quando o próprio diff mostra um efeito.
- **Tamanho:** de 50 a 100 linhas como referência. A 015 é a mais complexa e pode passar disso.

### Os 3 Es neste trabalho
O enunciado só nomeia os 3 Es. Esta é a nossa leitura, igual para todos os candidatos:

- **Estrutural:** muda componentes, fronteiras, dados ou integrações, e custa caro desfazer.
- **Evidente:** as fontes mostram que alguém escolheu um caminho. **Falta de motivo ou de alternativa não reprova aqui**: vira Needs Input na ADR.
- **Estável:** vigorou de fato. Teste revertido e plano nunca implementado falham aqui.

## 6. Hipóteses de partida

> Numeração anterior ao catálogo. A oficial está em `CATALOGO.md`.

Levantadas numa primeira leitura. **São hipóteses**: a etapa 1 confirma ou derruba cada uma.

| # | Decisão | Data provável | Evidência inicial | Atenção |
|---|---|---|---|---|
| 1 | Monólito Laravel com Blade | 2019-04-02 | ata do kickoff, `c5c258b` | o commit é da véspera da ata |
| 2 | PostgreSQL | 2019-04-02 | ata, `c5c258b` | "o Rafael já deixou configurado": sem porquê, Needs Input |
| 3 | Um schema por clínica | 2019-04-02 | ata, `7a4da6a` | Superseded pela 15 |
| 4 | Hospedagem em VPS única | 2019-04-02 | ata, `48fa4b5` | sem alternativas; Superseded pela 11 |
| 5 | Lembrete síncrono por comando agendado | 2019-06-03 | Slack, `2187466` | Superseded pela 6 |
| 6 | Fila Redis com worker dedicado | 2020-02-12 | Slack, `e4cf1d5`, `2fb26b9` | rejeitados: driver database e SQS |
| 7 | Interface `CanalLembrete` | 2020-03-10 | Slack, `850b301` | separada do SMS |
| 8 | SMS via Twilio | 2020-03-10 | Slack, `8aad430` | outros provedores não registrados; emendada pela 16 |
| 9 | API REST com versão na URL | 2021-02-17 | Slack, commits de março/2021 | rejeitada: versão no header |
| 10 | Sanctum com token opaco | 2021-02-17 | Slack, `4381c6b`, `e75f608` | rejeitado: JWT; `X-Clinica` caiu em `9356b12` |
| 11 | Migração para a AWS | 2021-06-07 | Slack, `69b2887`, `cad4e26` | só aparece depois de pronta: Needs Input |
| 12 | Anexos no S3 com URL temporária | 2021-08-10 | Slack, `72295a3`, `1eec607` | separada da 13 |
| 13 | Sessões no Redis | 2021-08-10 | Slack, `4e96d46` | alternativas não registradas |
| 14 | Criptografia de CPF e notas clínicas | 2022-05-04 | e-mail da DPO, `1be1d22`, `98ff77d` | pré-condição da 15 |
| 15 | Schema único com `tenant_id` | 2022-05-20 | ata, `396964c`, `08fab1a`, `827b1b7` | **divergência:** ata diz deploy; Helena (2023-10-17) diz custo. O "sim" de Thiago só sustenta que a conta caiu |
| 16 | WhatsApp principal, SMS de fallback | 2023-09-12 | Slack, `174d1ba`, `16d93d2` | rejeitados: só SMS e BSP |

São 16, o teto permitido. Para incluir outra, uma precisa sair.

**Fora, em princípio:** Scout + Meilisearch (teste revertido), Pint, upgrades de framework e de banco, hotfix de fuso, timeouts e backoff, serviço de disponibilidade, plano de GraphQL e microsserviço (nunca implementado).
**Duvidosos, para o portão da etapa 2:** anexos em disco local em 2019, Sentry, eventos de status, scheduler em contêiner próprio, remoção do e-mail (`5b4aca3`).

### Armadilhas do estado atual
- O S3 de desenvolvimento é o s3mock desde `23ac85a` (2025-07-08). Antes era minio, como o Slack diz.
- E-mail não é mais canal de lembrete; mailhog, cron da VPS e `tenants:migrate` não existem mais. A troca de `search_path` por clínica acabou; na config ele é fixo em `public`.
- A ata de 2022 previa `tenant_id` no payload do job. O job atual leva só `agendamentoId`.
- O `TenantScope` não filtra quando não há contexto ativo. É risco para o HLD.
- `AvisarListaEspera` só marca o registro e escreve log; não envia mensagem a ninguém.
- `docs/ARQUITETURA.md` retrata 2019.
- RDS, ElastiCache e balanceador vêm dos rastros, não do código. O HLD deve dizer isso.
