# ADR-015: Schema único com tenant_id

- **Status:** Accepted
- **Data:** 2022-05-20
- **Decisores:** Rafael Lima e Marcos Teixeira (autores da proposta); Juliana Prado, Thiago Fonseca e Beatriz Nogueira (participantes da reunião)
- **Relações:**
  - supersedes [ADR-003](ADR-003-um-schema-por-clinica.md)
  - amends [ADR-010](ADR-010-tokens-opacos-do-sanctum-para-o-app.md)
  - depends on [ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas-por-campo.md)

## Contexto e problema

O Horalis é um sistema de agendamento usado por várias clínicas, chamadas de tenants no código. Desde 2019, cada clínica tinha um schema próprio no PostgreSQL, com as mesmas tabelas ([ADR-003](ADR-003-um-schema-por-clinica.md)). O comando `tenants:migrate` aplicava cada mudança de tabela em um schema por vez.

Em 2022-04-12, uma coluna nova na tabela de agendamentos precisou passar por 380 schemas. O comando levou cerca de 5h30, com o código novo já no ar, e as clínicas ainda não migradas receberam erro 500 no painel e no app. O postmortem, de 2022-04-14, pediu que o modelo de multi-tenancy fosse avaliado até 2022-05-20.

A reunião aconteceu nesse dia. A ata registra dois problemas que qualquer opção precisava resolver:

1. o tempo de migration cresce com o número de clínicas, que eram 380, com previsão comercial de passar de 600 até o fim de 2023;
2. durante o deploy há "um estado misto, com parte das clínicas no schema novo e parte no antigo".

## Fatores de decisão

- **Tempo de migration que não dependa do número de clínicas.** Primeiro problema da ata; no postmortem, é um dos três fatores da causa raiz.
- **Deploy sem estado misto.** Segundo problema da ata; no postmortem, é outro desses fatores.
- **Proteção dos dados sensíveis sem a separação física.** A DPO, Paula Mendes, escreveu em 2022-05-03 que unificar "não é proibido, mas muda o nível de proteção". O e-mail foi lido na reunião, e a orientação virou condição para unificar.

## Opções consideradas

As quatro estão na ata de 2022-05-20, com estas letras:

- **(a)** Manter um schema por clínica e rodar as migrations em paralelo. Protótipo de Juliana.
- **(b)** Um banco por clínica. Levantada por Thiago "por completude".
- **(c)** Schema único com Row Level Security (RLS), em que o próprio PostgreSQL filtra as linhas. Trazida por Beatriz.
- **(d)** Schema único com coluna `tenant_id` e filtro na aplicação. Proposta de Rafael e Marcos. **Escolhida.**

## Decisão

Guardar os dados de todas as clínicas nas mesmas tabelas, em um só schema, com a coluna `tenant_id` dizendo de qual clínica é cada registro. O motivo registrado na ata é o deploy: "A migration passa a rodar uma vez só, independentemente do número de clínicas, e o deploy deixa de ter estado misto".

A ata define como isso funciona:

- os models filtram por `tenant_id`, por meio de um escopo global, e preenchem o campo na criação;
- um middleware identifica a clínica pelo usuário logado ou, na API, pelo token;
- os jobs carregam o `tenant_id` no payload;
- o `tenants:migrate` deixa de existir e volta o comando de migration normal do Laravel.

**O que muda na ADR-010:** o app continua com tokens do Sanctum e continua enviando o slug da clínica no login. Depois do login, a clínica passa a vir do dono do token, e não mais do header `X-Clinica` combinado em 2021-02-18. A tabela de tokens sai do schema da clínica e vai para o schema único (`08fab1a`).

**Por que depende da ADR-014:** a ata diz que a unificação "só começa depois que estiver em produção a criptografia de campos pedida pela DPO", porque, sem separação física, pesa mais ter dados sensíveis em texto claro. A condição inclui converter os dados existentes em todos os schemas, e a ata registra que isso ainda faltava confirmar (Needs Input).

## Prós e contras das opções

Tudo nesta seção vem da ata de 2022-05-20.

**(a) Migrations em paralelo**
- A favor: em teste com cópia do banco, 8 processos reduziriam as 5h30 para perto de 50 minutos.
- Contra: "Só reduz o tempo; não muda a natureza do problema". O tempo segue crescendo e o estado misto continua, só que mais curto.
- Contra: o paralelismo é limitado pela carga que o banco aguenta. Thiago lembrou que criar índices em paralelo em tabelas grandes pode prejudicar todas as clínicas.

**(b) Um banco por clínica**
- A favor: Needs Input.
- Contra: seriam 380 bancos para migrar, cada um com sua conexão.
- Contra: complica o custo e a gestão de conexões, e o limite de conexões do RDS já preocupava.

**(c) Schema único com RLS**
- A favor: Rafael registrou que a ideia "não é ruim em si" e pode ser revisitada se o time ganhar experiência.
- Contra: conflita com o pool de conexões. Uma requisição poderia herdar a variável de sessão da anterior e enxergar dados de outra clínica.
- Contra: ninguém do time dominava RLS, e erros nas políticas são difíceis de perceber em testes.

**(d) Schema único com `tenant_id` na aplicação**
- A favor: uma só migration para todas as clínicas, sem estado misto.
- A favor, como "efeito colateral bem-vindo": menos conexões e metadados e, provavelmente, uma instância de RDS menor. A ata separa isso do motivo.
- Contra: uma consulta que fuja do escopo global pode trazer dados de outra clínica. Mitigação combinada: testes de isolamento e revisão obrigatória de `withoutGlobalScopes` e `DB::table`.
- Contra: a separação física deixa de existir. Mitigação: a condição da ADR-014.

## Divergência entre fontes

### Motivo da escolha

- **Ata, 2022-05-20:** o motivo é o deploy. Sobre a economia no RDS, diz: "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia".
- **Helena Duarte, no Slack, 2023-10-17:** "a unificação do banco foi pra economizar no RDS".

**Adotada: a ata.** Ela é do dia da decisão, foi escrita por um dos proponentes e trata do custo justamente para negá-lo. O postmortem, anterior à reunião, aponta os mesmos dois problemas. A mensagem de Helena veio 17 meses depois, e ela não está entre os participantes da reunião em que se decidiu, embora tenha acompanhado a consulta à DPO.

Thiago respondeu a Helena: "sim, a conta caiu bastante depois disso". Isso sustenta a queda da conta, mas não permite atribuir a ele o custo como motivo.

### O que saiu diferente da ata

Para o que foi de fato implementado, vale o código:

| Combinado em 2022-05-20 | O que o repositório mostra |
|---|---|
| Jobs carregam o `tenant_id` no payload | O job de lembrete já levava a clínica desde 2020-02-13 (`2fb26b9`). O `827b1b7` a retirou, e ficou só o id do agendamento |
| Na API, a clínica vem do token, até 2022-06-10 | O `827b1b7` ainda lia o `X-Clinica`. A clínica só passou a vir do dono do token em 2022-07-12 (`9356b12`) |
| Cópia com verificação de contagem por tabela | O comando só imprime quantas linhas leu, sem comparar com o destino (`f60eb60`). O Slack não diz como as contagens foram conferidas |
| Testes de isolamento de rotas, consultas e jobs, até 2022-06-14 | Há testes do painel (`f61f605`, 2022-06-21), da API (`9356b12`) e do escopo global (`e5cb391`, 2024-09-10). Nenhum teste de job usa duas clínicas |
| Todas as tabelas de clínica têm `tenant_id` | A coluna entrou em sete tabelas, aceitando valor nulo, e nenhuma migration posterior a tornou obrigatória. A tabela de tokens ficou sem ela (`08fab1a`) |
| O escopo global filtra por `tenant_id` | Ele só filtra quando há uma clínica definida no contexto (`396964c`). O job de lembrete não define uma e busca o agendamento pelo id (`827b1b7`) |

## Consequências

### Positivas

- **Migration única.** O `tenants:migrate` foi removido em 2022-06-28 (`827b1b7`). A tabela da lista de espera, de 2023-08-08 (`7af58ab`), já nasceu em uma só migration, com `tenant_id` obrigatório.
- **Dados unificados sem diferença relatada.** Em 2022-06-27, Thiago informou no Slack: "janela de sábado concluída, contagens batendo em todas as tabelas".
- **Conta de infraestrutura menor.** Em 2023-10-17, Thiago confirmou no Slack que "a conta caiu bastante depois disso". A fonte não detalha quanto da queda veio da unificação.

### Negativas

- **O isolamento passou a depender da aplicação.** Em 2019, um banco único com a coluna `clinica_id` em cada tabela tinha sido descartado porque "basta uma consulta sem o filtro para mostrar dados de outra clínica" (ata do kickoff, 2019-04-02). A ata de 2022 reconhece esse risco e o aceita com as mitigações acima. Nenhuma fonte registra se a revisão obrigatória foi adotada.
- **Lembretes 3 horas adiantados.** A unificação reescreveu o comando que enfileira lembretes, e a comparação de horário passou a usar o relógio do banco, em UTC (`827b1b7`). O erro foi relatado em 2022-11-08 e corrigido na mesma noite (`81c9949`). No Slack, Juliana confirmou que ele veio dessa reescrita.
- **Tokens do app não foram copiados.** O comando de cópia, de 2022-06-14 (`f60eb60`), avisava que os pacientes precisariam entrar de novo. Nenhuma fonte registra como foi.

## Needs Input

- **Por que o `tenant_id` saiu do payload do job, contra o combinado?** Perguntar a Rafael Lima, autor do `827b1b7`, que deixou a empresa em 2024-06-28, ou a Beatriz Nogueira, responsável pelo item na ata.
- **Que versão do código rodava entre a cópia, no sábado 2022-06-25, e o commit de 2022-06-28?** Até esse commit, o painel e a API do repositório ainda apontavam para o schema da clínica. Perguntar a Thiago Fonseca, responsável pela janela, com Rafael, na ata.
- **Como uma clínica nova é criada desde então?** O `827b1b7` removeu o comando `tenants:criar`, e o repositório só cria clínicas em seeders e testes. Perguntar a Camila Rocha, tech lead.
- **Os schemas antigos foram apagados?** Nenhum commit ou rastro registra isso. Perguntar a Thiago Fonseca.
- **A instância do RDS foi reduzida?** As fontes dizem que a conta caiu, não o que mudou nela. Perguntar a Thiago Fonseca.
- **A conversão dos dados sensíveis terminou em todos os schemas antes da cópia?** A ata pedia a confirmação até 2022-05-27, e nenhuma fonte a registra. Perguntar a Thiago Fonseca, responsável pela janela, ou a Juliana Prado, responsável pelo item, que deixou a empresa em 2023-12-19.
- **Que vantagem havia em um banco por clínica?** A ata só registra os contras. Perguntar a Thiago Fonseca, que levantou a opção.

## Evidências

**Rastros**
- `contexto/atas/2022-05-20-reuniao-tenancy.md`: opções, motivo, riscos, condição e prazos. **Sustenta a data desta ADR.**
- `docs/postmortems/2022-04-12-deploy-travado.md`: incidente, causa raiz e pedido de avaliação.
- `contexto/emails/2022-05-03-dpo-criptografia.md`: orientação da DPO.
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: por que o banco único com `clinica_id` foi descartado em 2019.
- `contexto/slack/arquitetura.md`: `X-Clinica` (2021-02-18 15:20) e fim da janela (2022-06-27 09:10).
- `contexto/slack/geral.md`: lembretes adiantados (2022-11-08, 21:12 a 23:41) e custo (2023-10-17, 15:00 a 15:05).

**Commits e arquivos**
- `2fb26b9`, 2020-02-13: criação do job de lembrete, ainda com a clínica no payload.
- `396964c`, 2022-06-07: escopo global, em `app/Tenancy/BelongsToTenant.php` e `app/Tenancy/TenantScope.php`.
- `e75b0d0`, 2022-06-08: `app/Http/Middleware/IdentificarTenant.php`.
- `08fab1a`, 2022-06-09: `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`; as migrations saem de `database/migrations/tenant` e voltam para `database/migrations`.
- `f60eb60`, 2022-06-14: `app/Console/Commands/UnificarSchemas.php`, removido em 2022-08-09 (`d7a7363`).
- `f61f605`, 2022-06-21: `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`.
- `827b1b7`, 2022-06-28: fim do schema por clínica; altera `app/Jobs/EnviarLembreteAgendamento.php` e `app/Console/Commands/EnfileirarLembretes.php`.
- `9356b12`, 2022-07-12: `routes/api.php` passa a identificar a clínica pelo dono do token.
- `81c9949`, 2022-11-08: correção do horário dos lembretes.
- `7af58ab`, 2023-08-08: `database/migrations/2023_08_08_152000_create_lista_espera_table.php`.
- `e5cb391`, 2024-09-10: `tests/Feature/Tenancy/IdentificarTenantTest.php`.
