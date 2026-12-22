# ADR-016: WhatsApp como canal principal de lembretes, com SMS de reserva

- **Status:** Accepted
- **Data:** 2023-09-12
- **Decisores:** Rafael Lima (anunciou e justificou a mudança) e Juliana Prado (explicou a recusa dos BSPs); quem mais decidiu é Needs Input. Marcos Teixeira e Beatriz Nogueira implementaram; Helena Duarte trazia o pedido desde 2020
- **Relações:**
  - amends [ADR-007](ADR-007-interface-unica-para-canais-de-lembrete.md)
  - amends [ADR-008](ADR-008-lembretes-por-sms-com-twilio.md)

## Contexto e problema

Em 2023, o canal de lembretes configurado no repositório era um só, o SMS pelo Twilio, sem opção por clínica. O WhatsApp era um pedido antigo. Em 2020-03-10, Helena já dizia que "muitas pedem WhatsApp", mas Juliana considerou o oficial "bem burocrático" naquele momento, e o time ficou com o SMS.

Em julho e agosto de 2023, segundo Rafael, um piloto com 40 clínicas usou o WhatsApp. O Slack só fala dele no anúncio de 2023-09-12. Era preciso definir se o WhatsApp passaria a ser o canal das demais clínicas, o que fazer com o SMS e como chegar ao WhatsApp: direto na Meta ou por um BSP, empresa que intermedeia esse acesso.

## Fatores de decisão

Todos vêm do Slack de 2023-09-12:

- **Reduzir as faltas.** Rafael abriu a justificativa com os números do piloto: "faltas caíram de 18% pra 11%".
- **O paciente ler o lembrete.** Para Rafael, no SMS o "paciente lê muito menos que whatsapp".
- **Custo por mensagem.** Pesou contra o SMS, na fala de Rafael, e contra os BSPs, na de Juliana.
- **Quem guarda dado de paciente.** Juliana não queria "mais um intermediário".
- **Aceite do paciente.** Rafael: "o whatsapp só vai pra paciente com `aceita_whatsapp` marcado".

## Opções consideradas

As três aparecem no Slack de 2023-09-12, as duas últimas em resposta a perguntas de Thiago Fonseca:

- **WhatsApp direto na Cloud API da Meta, com SMS de reserva.** Anunciada por Rafael. **Escolhida.**
- **Ficar só no SMS.** Levantada por Thiago, depois do anúncio.
- **WhatsApp por um BSP.** Juliana contou que "olhamos dois BSPs", sem dizer quais (Needs Input).

## Decisão

O WhatsApp passa a ser o canal principal dos lembretes em todas as clínicas, e o SMS fica de reserva. O WhatsApp só é usado com o paciente que aceitou recebê-lo. Rafael resumiu a regra da reserva: "sem aceite, ou se a mensagem falhar, sai SMS como antes". O motivo foi o resultado do piloto, somado ao custo e à menor leitura do SMS.

O envio vai direto à Cloud API da Meta. Segundo Juliana, os dois BSPs avaliados cobravam a mais por mensagem e seriam mais um intermediário com dado de paciente. O acesso direto "ficou simples", segundo Rafael.

**Por que emenda a ADR-007:** o canal único vira uma cadeia, que tenta o WhatsApp e depois o SMS, na mesma ordem para todas as clínicas. O contrato `CanalLembrete` ganha o método `aceita`, que diz se o canal serve para aquele paciente. A interface continua em vigor.

**Por que emenda a ADR-008:** o SMS deixa de ser o canal de todos os lembretes e vira reserva. O Twilio continua sendo o provedor de SMS.

## Prós e contras das opções

Tudo nesta seção vem do Slack de 2023-09-12.

**WhatsApp direto na Cloud API, com SMS de reserva**
- A favor: nas clínicas do piloto, as faltas caíram de 18% para 11%, segundo Rafael.
- A favor: bastam "template aprovado no gerenciador da Meta e uma chamada HTTP por lembrete", segundo Rafael.
- Contra: Needs Input. Ninguém apontou desvantagem.

**Ficar só no SMS**
- A favor: "já que funcionava", na pergunta de Thiago.
- Contra: "o SMS é o 18% do piloto. é caro por mensagem e paciente lê muito menos que whatsapp", segundo Rafael.

**WhatsApp por um BSP**
- A favor: Thiago achava que "era o caminho mais comum".
- Contra: os dois avaliados "cobram por mensagem em cima do que a meta já cobra", e seria "mais um intermediário guardando dado de paciente", segundo Juliana.

## Divergência entre fontes

- **O piloto é anterior ao código.** O Slack situa o piloto em julho e agosto de 2023. No Git, a primeira menção ao WhatsApp fora da pasta `contexto` é o `174d1ba`, de 2023-09-05, e nenhum commit permite escolher o canal por clínica. **Adotado: o Slack**, para o piloto e seus números, porque Rafael os relata ao time e o repositório não os desmente, só não os mostra. Como o piloto rodou é Needs Input.
- **O anúncio é anterior ao commit.** Rafael anunciou "a partir de hoje" às 10:00 de 2023-09-12, e às 10:05 Marcos descreveu a cadeia como pronta. O `16d93d2`, que liga o WhatsApp e cria a cadeia, é das 16:00. **Adotado: o Slack**, para a decisão, **e o Git**, para o que foi implementado. O dia é o mesmo, e a data da ADR não muda. A hora em que a mudança chegou à produção não está registrada.

## Consequências

### Positivas

- **Menos faltas nas clínicas do piloto.** O resultado de 18% para 11% é de 40 clínicas, em julho e agosto de 2023, antes da adoção geral. Quando Helena pediu para divulgá-lo, Rafael impôs a ressalva: "só fala 'nas clínicas do piloto'". Nenhuma fonte mede as faltas depois da adoção geral (Needs Input).
- **O código do job não mudou.** Marcos escreveu que "quase não mexemos no job", e os commits `174d1ba` e `16d93d2` não o alteram. O efeito muda em um caso: sem canal que sirva para o paciente, o envio agora gera uma falha, em vez de contar como feito.

### Negativas

Nenhuma fonte relata problema causado pela mudança (Needs Input). O código mostra três limites, sem registro de que alguém os tenha discutido:

- **O aceite só é gravado no cadastro.** O campo nasce falso para todos, inclusive para quem já era paciente (`e1dc55f`, 2023-09-06), e o painel nunca teve rota para editar paciente. Pelo código, quem foi cadastrado sem aceite continua no SMS.
- **O aceite não chegou à API do app.** Em 2023-09-12, Beatriz escreveu que "no app entra na próxima versão". Até o estado atual do repositório, a API não lê nem grava esse campo.
- **Para quem aceitou o WhatsApp, a reserva só reage a erro na chamada.** Rafael disse "se a mensagem falhar", e no código o SMS sai quando o envio à Meta gera erro (`16d93d2`). O sistema não consulta nem recebe a situação da entrega, então uma mensagem aceita pela Meta e não entregue não aciona o SMS.

**E-mail fora das opções.** O `16d93d2` também tirou o e-mail da lista de canais possíveis. O código dele só foi apagado depois, como conta a [ADR-008](ADR-008-lembretes-por-sms-com-twilio.md).

## Needs Input

- **Quem decidiu, e quando?** O Slack traz o anúncio pronto, sem a conversa anterior. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Marcos Teixeira.
- **Quando o piloto começou e como rodou, se o código é de setembro?** Só se sabem os meses e o número de clínicas, não quais eram nem como as faltas foram medidas. Perguntar a Marcos Teixeira, autor do canal.
- **Como o aceite foi colhido no piloto e entre quem já era paciente, e por que ele é exigido?** O campo só surgiu em 2023-09-06, e nenhuma fonte cita carga de aceites. Perguntar a Beatriz Nogueira, autora do campo, ou a Helena Duarte.
- **Quais eram os dois BSPs e quanto cobravam?** Só há o resumo de Juliana, que deixou a empresa em 2023-12-19. Perguntar a ela ou a Marcos Teixeira.
- **A mudança teve desvantagens, e as faltas caíram nas demais clínicas?** As fontes param no anúncio e nos números do piloto. Perguntar a Helena Duarte, que os divulgou no LinkedIn, ou a Marcos Teixeira.

## Evidências

**Rastros**
- `contexto/slack/geral.md`: anúncio, números, alternativas e ressalva (2023-09-12, 10:00 a 10:32). **Sustenta a data desta ADR.** Também traz a divulgação dos números (2023-09-13 09:40) e as saídas de Juliana (2023-12-19 17:30) e de Rafael (2024-06-28 16:50).
- `contexto/slack/arquitetura.md`: pedido de WhatsApp e motivo para adiá-lo (2020-03-10, 10:06 a 10:22).

**Commits e arquivos**
- `174d1ba`, 2023-09-05: cria `app/Lembretes/Canais/WhatsAppCloud.php`, ainda sem uso.
- `e1dc55f`, 2023-09-06: campo `aceita_whatsapp` no banco e no cadastro, em `app/Http/Controllers/PacienteController.php`.
- `16d93d2`, 2023-09-12: cria `app/Lembretes/CanalComFallback.php` e `app/Lembretes/FabricaDeCanais.php`, acrescenta `aceita` ao contrato e troca a variável `LEMBRETES_CANAL` pela lista em `config/lembretes.php`.
- `0e38e8f`, 2023-09-19: testes da cadeia, em `tests/Unit/CanalComFallbackTest.php` e `tests/Feature/Lembretes/EnviarLembreteTest.php`.
- `routes/web.php`: rotas de paciente, sem edição.
