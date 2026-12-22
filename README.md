# Horalis: arqueologia de decisões

Reconstrução das decisões de arquitetura da Horalis, um SaaS de agendamento para clínicas, a partir do código, do histórico do git e de rastros incompletos (atas, e-mails, Slack e postmortem). A regra do trabalho foi não inventar: o que as fontes não respondem está marcado como Needs Input, e onde elas discordam, a divergência está registrada.

O enunciado original está no commit base: `git show 683762f:README.md`.

## Como navegar

| Parte | Onde está | O que traz |
|---|---|---|
| Índice das decisões | [docs/adrs/README.md](docs/adrs/README.md) | Lista, linha do tempo, grafo de relações e o que não virou ADR |
| ADRs | [docs/adrs/](docs/adrs/) | 16 decisões, de 2019 a 2023 |
| HLD | [docs/HLD.md](docs/HLD.md) | A Horalis como está no HEAD, com os riscos |
| C4 | [C1](docs/c4/horalis-c1.puml), [C2](docs/c4/horalis-c2.puml), [C3](docs/c4/horalis-c3.puml) | Contexto, containers e componentes em PlantUML |

**Ordem sugerida de leitura:**

1. O índice, para ter a linha do tempo.
2. O C1 e o C2, e depois o HLD, para saber como o sistema é hoje.
3. O C3, para os componentes da aplicação.
4. As ADRs, começando pela do [schema único com tenant_id](docs/adrs/ADR-015-schema-unico-com-tenant-id.md), em que as fontes divergem sobre o motivo da unificação.

Para gerar as imagens a partir dos arquivos `.puml`:

```bash
java -jar plantuml.jar -tpng "docs/c4/*.puml"
```

## Diagramas C4

Clique em um diagrama para ampliar.

### C1: contexto

[![C1, contexto da Horalis](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c1.png)](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c1.png)

### C2: containers

[![C2, containers da Horalis](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c2.png)](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c2.png)

### C3: componentes

[![C3, componentes da Horalis](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c3.png)](https://raw.githubusercontent.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/processo/execucao/renderizados/horalis-c3.png)

## Ferramentas de IA

| Ferramenta | Papel |
|---|---|
| Claude Code, com Claude Opus 5.6 e depois Claude Sonnet 5.6 | Plano, orquestração das etapas, catálogo e índice |
| Agente `arqueologo` | Levantar evidências de um recorte do código, do git e dos rastros |
| Agente `redator-adr` | Escrever uma única ADR já aprovada |
| Agente `redator-arquitetura` | Escrever o HLD e os diagramas C4 |
| Agente `validador-fatos` | Tentar refutar cada entrega contra as fontes, sem editar |
| Comando `/desafio` | Retomar o trabalho entre sessões, a partir de um arquivo de controle |

Os agentes e o comando foram definidos para este trabalho. Como apoio sem IA, um script em Python confere hashes, caminhos, datas, relações e o que mudou no repositório, e o PlantUML compila os diagramas.

O plugin de ADRs usado no curso não foi executado, porque traduz o status e o Needs Input e estima datas sem fonte. O modelo MADR e as regras de C4 e Mermaid do curso foram adaptados nos agentes acima.

## Como o trabalho foi organizado

Cada etapa só começava depois de eu aprovar a anterior, e cada validador só rodava depois de eu autorizar.

1. **Ambiente:** histórico completo (163 commits no base), Java e PlantUML.
2. **Investigação:** quatro `arqueologo` em paralelo, um por recorte (tenancy, lembretes, API e infraestrutura, estado atual). Cada um leu o código, o `git log` e os rastros do seu tema. Quatro validadores conferiram os dossiês.
3. **Catálogo:** os dossiês viraram uma lista de decisões, com datas, relações, Needs Input, divergências e descartados. Nenhuma ADR foi escrita antes de eu aprovar essa lista.
4. **ADR piloto:** a do schema único, a mais difícil. Depois da validação, ela virou o modelo de formato.
5. **Demais ADRs:** três lotes, um redator por ADR, um validador por grupo, e no fim uma passagem para fechar as relações.
6. **Índice, HLD e C4,** nessa ordem: o índice sai dos metadados das ADRs, o HLD do código no HEAD, e o C4 usa os nomes do HLD.
7. **README,** a partir do diário mantido durante o trabalho.

Para pesar o que virava ADR, usei a regra dos 3 Es: a decisão precisa ser estrutural, evidente e estável. Falta de motivo não derruba o "evidente"; vira Needs Input.

## Registro do processo

O plano, o controle das etapas, o diário, o catálogo, os dossiês, os relatórios de validação, os agentes e o comando `/desafio` estão na [branch processo](https://github.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/tree/processo), separada para que a main tenha só a entrega.

## Prompts

O pedido que abriu o trabalho (trecho):

```text
o arquivo @challenge.html possui um desafio que eu tenho que executar no meu repositório
@mba-ia-desafio-arqueologia-de-decisoes/ . Eu gostaria de um passo a passo de como
executar o desafio, sendo quais são as etapas e como eu devo executá-las. [...]
Vamos criar um plano de execução do desafio podendo quebrá-lo em etapas de execução que
podem ficar gravadas em um arquivo de controle de execução já que não vamos realizar o
desafio de uma só vez. Assim, podemos ter um agente orquestrador e múltiplos agentes
(workers) para a execução dos passos. Também podemos ter agentes de validação após algum
agente worker finalizar seu trabalho que poderá ser disparado pelo orquestrador após
confirmação. Fique atento no workflow solicitado para executar o desafio e os critérios
de aceite. [...]
```

As regras do redator de ADR (trecho do agente):

```text
- Reabra na fonte cada hash, data e citação. O dossiê pode estar errado.
- Trate de uma decisão só. Outras decisões aparecem apenas como relação.
- Escreva do ponto de vista da época no contexto e na decisão. O que veio depois entra
  em consequências, com data.
- Motivo, alternativa e consequência precisam de fonte identificável no texto. Sem fonte,
  escreva `Needs Input` e diga o que falta saber e a quem perguntar.
- `Fatores de decisão` e `Prós e contras das opções` são onde é mais fácil inventar. Cada
  item cita a fonte. Vantagem conhecida da tecnologia que ninguém mencionou não entra.
```

As instruções do validador (trecho do agente):

```text
Você é o avaliador cético da entrega [...]. Tente **refutar** os arquivos indicados.
[...]
Para cada afirmação factual, abra a fonte (`git show`, arquivo ou rastro) e classifique:
- **ERRO**: a fonte contradiz, ou o item viola um critério de aceite.
- **SEM FONTE**: pode ser verdade, mas nada sustenta. Deveria ser Needs Input.
- **IMPRECISO**: exagera, mistura datas ou atribui à pessoa errada.

Procure especialmente: motivo inventado; hipótese apresentada como fato; duas decisões
numa ADR; data fora da janela; citação alterada; divergência omitida; [...]
```

## Onde a IA errou

Os erros abaixo foram pegos pelos validadores que montei para isso e conferidos na fonte antes da correção.

### 1. Aviso escrito como fato

- **Erro:** a primeira versão da ADR do schema único dizia que os pacientes precisaram entrar de novo no app.
- **Evidência:** o commit `f60eb60` só traz um aviso no comando de cópia, de que eles "vão precisar entrar de novo". Nada registra que aconteceu.
- **Correção:** o aviso passou a ser citado como aviso.

### 2. Commit resumido pela mensagem

- **Erro:** a ADR da API versionada listava as mudanças dentro da v1 sem a mais grave delas.
- **Evidência:** o diff do `5da94bb` remove `profissional_id` e `servico_id` da resposta, com a API já em produção. A mensagem do commit não sugere isso.
- **Correção:** a remoção dos campos entrou na ADR.

### 3. Citação que não era literal

- **Erro:** a ADR do WhatsApp punha entre aspas "já funcionava".
- **Evidência:** em `contexto/slack/geral.md`, 2023-09-12, a frase é "já que funcionava".
- **Correção:** citação literal.

### 4. Fluxo do lembrete que desistia cedo demais

- **Erro:** o HLD encerrava o fluxo do lembrete na tabela `failed_jobs`.
- **Evidência:** a marca que impede enfileirar de novo vale uma hora (`app/Console/Commands/EnfileirarLembretes.php`), e `lembrete_enviado_em` só é gravado no sucesso. O agendamento volta para a fila, e a mensagem pode se repetir.
- **Correção:** o fluxo e o risco de repetição foram reescritos.

### 5. Seta que o código não tem

- **Erro:** no C3, os controllers apareciam gravando a sessão e contando o limite de requisições no Redis.
- **Evidência:** quem faz isso são os grupos de middleware `web` e `api`, em `app/Http/Kernel.php`.
- **Correção:** entrou um componente de middlewares, no C3 e no HLD.

### 6. Régua que derrubaria decisões reais

- **Erro:** três levantamentos descartaram candidatos porque nenhum motivo estava registrado.
- **Evidência:** a mesma régua derrubaria PostgreSQL, a VPS e a AWS, que também não têm motivo nas fontes.
- **Correção:** uma definição única dos 3 Es, em que a falta de motivo vira Needs Input, e os descartes foram refeitos.
