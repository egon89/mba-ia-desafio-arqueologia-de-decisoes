# ADR-008: Lembretes por SMS com Twilio

- **Status:** Accepted
- **Data:** 2020-03-10
- **Decisores:** Rafael Lima (escolheu o SMS e o Twilio); Helena Duarte (trouxe o problema e o pedido das clínicas); Juliana Prado e Marcos Teixeira (participantes da conversa)
- **Relações:**
  - amended by [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md)
  - depends on [ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md)

## Contexto e problema

Em março de 2020, o lembrete de consulta do Horalis saía só por e-mail, como no escopo do MVP de 2019. Em 2020-03-10, Helena contou no Slack que tinha conversado com seis clínicas naquela semana e que todas diziam a mesma coisa: "paciente não lê e-mail". Contou também que a Odonto Vila Mariana, uma das três parceiras do MVP, tinha medido as faltas: "faltas subiram pra 22% em fevereiro". O número é dessa clínica e desse mês, e a mensagem não informa o valor anterior. Era preciso decidir por qual meio avisar o paciente e, se fosse um meio novo, quem faria o envio.

## Fatores de decisão

Todos vêm da conversa no Slack de 2020-03-10:

- **O paciente precisa ver o lembrete.** Para Helena, "o paciente não abre o e-mail, não é questão de horário".
- **Reduzir as faltas.** Para Rafael, "ficar só no e-mail não resolve as faltas".
- **O que as clínicas pediam.** Helena respondeu: "SMS. e muitas pedem WhatsApp".
- **Não construir o envio em casa.** Rafael queria "provedor externo, não vou inventar nada".

## Opções consideradas

As três estão na conversa de 2020-03-10. Nenhum outro provedor de SMS aparece no Slack, nas atas ou no histórico do repositório (Needs Input).

- **SMS por um provedor externo, o Twilio.** Helena trouxe o pedido de SMS das clínicas, e Rafael, o provedor. **Escolhida.**
- **Continuar só no e-mail e melhorar texto e horário**, com um envio 24h antes e outro 2h antes. Sugerida por Marcos.
- **WhatsApp já em 2020.** Pedido de clínicas, trazido por Helena.

## Decisão

Enviar os lembretes por SMS, no lugar do e-mail, usando o Twilio como provedor externo. Rafael fechou a escolha com "vamos de SMS", porque continuar só no e-mail não resolveria as faltas. Escolheu o Twilio porque tinha olhado o serviço e visto "API simples e tem número brasileiro". O canal seria o mesmo para todas as clínicas: "um canal pra todo mundo, configurado no .env".

**Por que depende da ADR-007:** na mesma conversa, Rafael definiu que o job de lembrete não chamaria o Twilio direto e que "o SMS é outra implementação" da interface de canais.

## Prós e contras das opções

Tudo nesta seção vem da conversa de 2020-03-10.

**SMS com Twilio**
- A favor: era o que as clínicas pediam, segundo Helena, e "dá pra fazer rápido", segundo Juliana.
- A favor: o Twilio tem API simples e número brasileiro, segundo Rafael.
- Contra: Needs Input. Ninguém apontou desvantagem na conversa. O custo só foi perguntado no dia seguinte.

**E-mail com texto e horário melhores**
- A favor: Needs Input. Marcos fez a sugestão sem citar uma vantagem.
- Contra: mudar o horário não ajuda se o paciente não abre o e-mail, segundo Helena, com quem Rafael concordou.

**WhatsApp já em 2020**
- A favor: "muitas pedem WhatsApp", segundo Helena.
- Contra: "whatsapp oficial hoje é bem burocrático", segundo Juliana. Helena também o via como "mais complicado".

## Divergência entre fontes

As fontes divergem sobre em quais clínicas o SMS entrou:

- **Slack, 2020-03-16:** Marcos escreveu "SMS em produção nas 3 parceiras primeiro. o resto na semana que vem se não aparecer problema".
- **Código, mesmo dia:** o `ecca671` troca o padrão do canal, que vale para o sistema inteiro. Nenhum commit permite escolher o canal por clínica.

**Adotada: o Slack**, para o que estava em produção, porque o .env de produção não fica no repositório e Marcos cuidou da integração. Ele confirma só as três parceiras. A expansão às demais era um plano com condição, e nenhuma fonte registra se ou quando ela ocorreu, nem como o recorte foi feito. O "sai SMS como antes", de 2023, só sugere que ela aconteceu (Needs Input).

## Consequências

### Positivas

- **SMS em produção em seis dias.** A conta do Twilio foi criada em 2020-03-11, a integração entrou em 2020-03-12 (`8aad430`) e, em 2020-03-16, Marcos anunciou o SMS nas três parceiras. Nenhuma fonte mede o efeito do SMS sobre as faltas em 2020 (Needs Input).

### Negativas

- **Telefone sem DDD.** O envio só acrescentava o código do país ao número cadastrado. Em 2020-09-09, o `13eb367` passou a assumir o DDD 11 quando ele falta.
- **Custo por mensagem e leitura menor que a do WhatsApp.** Em 2023-09-12, Rafael explicou por que não ficar só no SMS: "é caro por mensagem e paciente lê muito menos que whatsapp". Na mesma resposta, associou o SMS à taxa de 18% de faltas do piloto do WhatsApp. Esse número não se compara aos 22% de 2020, que são de uma só clínica.
- **Lembretes sujeitos à instabilidade do provedor.** Em 2024-03-12, Thiago Fonseca relatou que, na véspera, o Twilio estava "estourando timeout direto", com "job de lembrete preso e alguns repetidos". Ele atribuiu as repetições aos tempos limite do job e do worker, que ajustou em seguida.

**Saída do e-mail.** O `8aad430`, de 2020-03-12, ainda mantinha o e-mail como canal padrão. A troca para SMS veio no `ecca671`, de 2020-03-16. O código do canal de e-mail continuou no repositório até 2023-12-05, quando o `5b4aca3` o apagou sem registrar o motivo (Needs Input). Desde o `16d93d2`, de 2023-09-12, ele já não podia ser usado.

**Emendada pela [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md) em 2023-09-12.** O WhatsApp virou o canal principal e o SMS passou a reserva, para o paciente sem aceite ou quando a mensagem falha. O Twilio continua sendo o provedor de SMS.

## Needs Input

- **Outros provedores de SMS foram avaliados?** Rafael só escreveu que olhou o Twilio. Perguntar a ele, que deixou a empresa em 2024-06-28, ou a Marcos Teixeira, que fez a integração.
- **Como o SMS ficou só nas três parceiras, se a configuração era global, e se e quando chegou às demais clínicas?** O anúncio de 2023-09-12 diz que, sem WhatsApp, "sai SMS como antes", mas não desde quando nem em quais clínicas. Perguntar a Marcos Teixeira.
- **O SMS reduziu as faltas em 2020?** Só há o número de fevereiro, anterior à mudança e de uma clínica. Perguntar a Helena Duarte, que recebeu a medição da Odonto Vila Mariana.
- **Quanto custava cada SMS, e isso pesou na escolha?** Helena perguntou em 2020-03-11, e Marcos respondeu "uns centavos, te mando a planilha". A planilha não está entre os rastros. Perguntar a Marcos Teixeira.
- **Que desvantagens do SMS e que vantagens de manter o e-mail foram discutidas?** A conversa não traz nenhuma. Perguntar a Marcos Teixeira, que sugeriu o e-mail, ou a Helena Duarte.
- **Por que o código de e-mail foi apagado em 2023?** Ele já estava sem uso havia três meses, mas o motivo não foi registrado. Perguntar a Juliana Prado, autora do commit, que deixou a empresa em 2023-12-19, ou a Marcos Teixeira.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: problema, alternativas e escolha (2020-03-10, 10:02 a 10:31). **Sustenta a data desta ADR.** Também traz a conta e o custo (2020-03-11, 14:10 a 14:15), a entrada em produção (2020-03-16 11:45) e a instabilidade do Twilio (2024-03-12, 09:50 a 09:56).
- `contexto/slack/geral.md`: SMS como reserva e comparação com o WhatsApp (2023-09-12, 10:00 a 10:18); saídas de Juliana (2023-12-19 17:30) e de Rafael (2024-06-28 16:50).
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: lembrete por e-mail no escopo do MVP.

**Commits e arquivos**
- `8aad430`, 2020-03-12: cria `app/Lembretes/Canais/SmsTwilio.php` e `config/lembretes.php`, com e-mail ainda como padrão.
- `ecca671`, 2020-03-16: o padrão passa a ser SMS, em `config/lembretes.php` e no .env.example.
- `13eb367`, 2020-09-09: DDD padrão, em `app/Lembretes/Telefone.php`.
- `16d93d2`, 2023-09-12: o SMS passa a segundo canal, depois do WhatsApp.
- `5b4aca3`, 2023-12-05: remove `app/Lembretes/Canais/EmailCanal.php`.
