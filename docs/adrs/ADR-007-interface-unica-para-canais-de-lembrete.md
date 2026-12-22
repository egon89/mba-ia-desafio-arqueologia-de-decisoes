# ADR-007: Interface única para canais de lembrete

- **Status:** Accepted
- **Data:** 2020-03-10
- **Decisores:** Rafael Lima (propôs a interface e o canal único), a partir de um pedido de Helena Duarte; Juliana Prado e Marcos Teixeira participaram da conversa
- **Relações:**
  - amended by [ADR-016](ADR-016-whatsapp-como-canal-principal-de-lembretes.md)
  - depends on [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)

## Contexto e problema

Em março de 2020, os lembretes de consulta saíam só por e-mail. O job `EnviarLembreteAgendamento`, criado em fevereiro, montava e disparava o e-mail ele mesmo (`2fb26b9`).

Na manhã de 2020-03-10, o time decidiu no Slack passar a enviar por SMS, assunto da [ADR-008](ADR-008-lembretes-por-sms-com-twilio.md). Helena contou que muitas clínicas também pediam WhatsApp, e Juliana respondeu que o oficial era "bem burocrático" naquele momento. O segundo meio de envio estava entrando, e um terceiro já era esperado.

Faltava definir como o job falaria com cada meio de envio e quem escolheria o meio usado.

## Fatores de decisão

Os dois vêm do Slack de 2020-03-10:

- **Preparar o sistema para o WhatsApp.** Helena: "um dia vai ter WhatsApp, deixa preparado".
- **Começar simples na escolha do canal.** Rafael: "por enquanto simples".

## Opções consideradas

As quatro vêm do Slack de 2020-03-10 e respondem a duas perguntas:

- **Como o job envia: por uma interface de canal**, com cada meio de envio como implementação dela. Proposta de Rafael. **Escolhida.**
- **Como o job envia: chamando o Twilio direto.** Citada por Rafael, já para afastá-la.
- **Quem escolhe o canal: o sistema**, com um canal só para todas as clínicas. Proposta de Rafael. **Escolhida.**
- **Quem escolhe o canal: cada clínica**, nas suas configurações. Levantada por Juliana, como pergunta. Adiada.

## Decisão

O job de lembrete depende da interface `CanalLembrete`, e não de um provedor. Rafael a definiu assim: "o job não chama o Twilio direto. cria uma interface `CanalLembrete` com `enviar($paciente, $mensagem)`, e o e-mail vira só uma implementação dela". O motivo é o pedido de Helena, a que Rafael respondeu: "quando vier whatsapp é só mais uma".

Como regra de uso da interface, vale "um canal pra todo mundo, configurado no .env".

**Por que depende da ADR-006:** quem chama a interface é o job que o worker da fila executa. Foi a ADR-006 que tirou o envio de dentro do comando agendado.

## Prós e contras das opções

Tudo nesta seção vem do Slack de 2020-03-10.

**Interface de canal**
- A favor: um meio novo, como o WhatsApp, entra como "só mais uma" implementação.
- Contra: Needs Input. Ninguém citou um.

**Job chamando o Twilio direto**
- A favor: Needs Input. Ninguém citou um.
- Contra: não atende ao pedido de deixar o sistema preparado para o WhatsApp. É o que se lê da resposta de Rafael a Helena.

**Um canal para todas as clínicas**
- A favor: é o caminho "simples" para aquele momento.
- Contra: Needs Input. O "por enquanto" indica que a regra era provisória, mas não diz o que a limitava.

**Canal escolhido por clínica**
- A favor e contra: Needs Input. Juliana perguntou sem defender a opção, e Rafael só deu a entender que seria menos simples.

## Divergência entre fontes

O Slack, às 10:24 de 2020-03-10, cita um só método na interface, `enviar`. No Git, às 10:40 do mesmo dia, ela já nasce com dois, `nome` e `enviar` (`850b301`). **Adotado: o código**, para o que foi implementado. O Slack continua sendo a fonte da decisão e do motivo, que a diferença não altera.

## Consequências

### Positivas

- **O SMS entrou sem alterar o job.** Dois dias depois, em 2020-03-12, o `8aad430` acrescentou a implementação de SMS e a leitura do canal pela variável `LEMBRETES_CANAL`.
- **O WhatsApp entrou quase como previsto.** Em 2023-09-12, Marcos escreveu no Slack: "entrou como mais uma implementação do `CanalLembrete` [...] quase não mexemos no job". Juliana completou: "a interface de 2020 se pagou". Os dois commits da mudança, `174d1ba` e `16d93d2`, não tocam no job.
- **O e-mail saiu sem alterar o job.** Ele deixou de ser uma opção em 2023-09-12 (`16d93d2`), e a classe, já sem uso, foi apagada em 2023-12-05 (`5b4aca3`).

### Negativas

As duas primeiras estão no código, sem relato de que alguém as tenha percebido:

- **Paciente sem contato passou a contar como avisado.** Antes, o job parava sem gravar nada quando faltava o e-mail. Desde o `850b301`, a implementação de e-mail retorna sem enviar, e o job marca o lembrete como enviado mesmo assim. A de SMS repetiu isso para quem não tem telefone (`8aad430`). Desde o `16d93d2`, a falta de canal para o paciente gera uma falha.
- **O e-mail perdeu o modelo próprio.** A mensagem virou um texto único para qualquer canal, e o `850b301` apagou o modelo de e-mail, que levava o nome da clínica no assunto.
- **Percepção do time:** Needs Input. Nenhuma fonte relata problema causado pela interface ou pelo canal único.

**Emendada pela ADR-016 em 2023-09-12.** O canal único deu lugar a uma cadeia, que tenta o WhatsApp e depois o SMS. A lista de canais passou a ficar em `config/lembretes.php`, e a variável `LEMBRETES_CANAL` deixou de existir. O contrato ganhou o método `aceita`, que diz se o canal serve para aquele paciente (`16d93d2`). A interface continua em vigor, e a cadeia é uma implementação dela. A ordem segue igual para todas as clínicas.

## Needs Input

- **Por que nunca houve canal por clínica?** A ideia foi adiada em 2020, e nenhuma fonte volta a ela. O histórico das migrations, dos models e das telas não mostra essa configuração. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Helena Duarte, que ouvia os pedidos das clínicas.
- **Como o canal variou entre clínicas nas duas implantações graduais?** O SMS foi primeiro para as "3 parceiras" (Slack, 2020-03-16), e o WhatsApp teve um piloto com 40 clínicas em julho e agosto de 2023 (Slack, 2023-09-12). O repositório não mostra como separá-las. Perguntar a Marcos Teixeira, autor dos dois canais.
- **Que prós, contras e limitações as opções tinham?** A conversa só registra os pontos acima, e depois dela as fontes só trazem elogios à interface. Perguntar a Rafael Lima ou a Marcos Teixeira, que mais trabalhou nos canais.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: pedido, interface e canal único (2020-03-10, 10:02 a 10:31). **Sustenta a data desta ADR.** Também traz o SMS nas parceiras (2020-03-16 11:45).
- `contexto/slack/geral.md`: WhatsApp como mais uma implementação (2023-09-12, 10:00 a 10:06) e saída de Rafael (2024-06-28 16:50).

**Commits e arquivos**
- `2fb26b9`, 2020-02-13: job de lembrete, em `app/Jobs/EnviarLembreteAgendamento.php`.
- `850b301`, 2020-03-10: cria `app/Lembretes/CanalLembrete.php` e a implementação de e-mail; o job passa a receber a interface; remove `app/Mail/LembreteConsulta.php` e `resources/views/emails/lembrete.blade.php`.
- `8aad430`, 2020-03-12: `app/Lembretes/Canais/SmsTwilio.php` e `config/lembretes.php`.
- `174d1ba`, 2023-09-05: `app/Lembretes/Canais/WhatsAppCloud.php`.
- `16d93d2`, 2023-09-12: `aceita` no contrato, `app/Lembretes/CanalComFallback.php` e `app/Lembretes/FabricaDeCanais.php`.
- `5b4aca3`, 2023-12-05: remove `app/Lembretes/Canais/EmailCanal.php`.
