# ADR-005: Envio síncrono de lembretes por comando agendado

- **Status:** Superseded
- **Data:** 2019-06-03
- **Decisores:** Rafael Lima (aceitou o envio síncrono); Juliana Prado (apresentou o comando)
- **Relações:**
  - superseded by [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md)
  - relates to [ADR-004](ADR-004-producao-em-uma-unica-vps.md)

## Contexto e problema

O escopo do MVP, combinado com três clínicas parceiras, incluía um "lembrete do atendimento para o paciente por e-mail". O kickoff de 2019-04-02 definiu duas peças: o e-mail sairia pelo "SMTP do provedor da VPS por enquanto" e os lembretes, por um "comando agendado no cron (detalhes com a Juliana)". A ata não diz se o próprio comando enviaria os e-mails.

Esse ponto aparece em 2019-06-03, no Slack. Juliana anunciou o lembrete pronto: "comando `lembretes:enviar` no cron a cada 10 min, pega quem tem atendimento nas próximas 24h e manda". Dois minutos depois, Rafael respondeu: "boa. por enquanto síncrono mesmo, são 3 clínicas".

## Fatores de decisão

- **Poucas clínicas.** É o único motivo registrado para o envio síncrono: "são 3 clínicas" (Rafael, Slack, 2019-06-03).

## Opções consideradas

- **Envio síncrono dentro do comando agendado.** Apresentado por Juliana e aceito por Rafael. **Escolhida.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Enviar os lembretes de dentro do comando `lembretes:enviar`, um e-mail após o outro, na mesma execução que busca os agendamentos. O "por enquanto" de Rafael mostra que a escolha foi tratada como provisória, mas nenhuma fonte da época diz o que levaria a revê-la.

A documentação de arquitetura de 2019 e o código descrevem o funcionamento:

- o cron do servidor chama o agendador do Laravel a cada minuto, e o agendador roda o comando a cada 10 minutos;
- o comando passa por todas as clínicas e busca os agendamentos das próximas 24 horas ainda sem lembrete;
- cada e-mail é enviado na hora, pelo SMTP configurado, e o envio fica marcado em `lembrete_enviado_em`.

O cron e o SMTP eram os da VPS da ADR-004. Nenhuma fonte diz que uma decisão condicionou a outra.

## Prós e contras das opções

**Envio síncrono dentro do comando agendado**
- A favor: atendia à escala do momento, de três clínicas (Rafael, Slack, 2019-06-03).
- Contra: nenhum registrado na época (Needs Input). Os problemas relatados em 2020 estão em Consequências.

As fontes não registram outra opção para comparar.

## Divergência entre fontes

### Quem escreveu o comando

- **Juliana Prado:** a ata de 2019-04-02 deixa os lembretes com ela, e é ela quem anuncia "lembrete por e-mail pronto" em 2019-06-03. Em 2020-02-11, afirma a autoria no Slack: "quando eu escrevi isso eram 3 clínicas".
- **Rafael Lima:** é o autor do commit que cria o comando, o `2187466`, de 2019-06-04, um dia depois do anúncio.

**Adotada: nenhuma.** As fontes não explicam a diferença, e ela não altera a decisão nem a data.

## Consequências

### Positivas

- **Execução rápida com três clínicas.** Em 2020-02-11, Juliana lembrou no Slack que, nessa época, o comando "rodava em 20 segundos".

### Negativas

As duas foram relatadas no Slack em 2020-02-11:

- **Execução mais longa que o intervalo.** Marcos Teixeira viu no log que o comando, na véspera, às 18h, "levou 14 min pra rodar". Juliana apontou a causa: "o envio é síncrono, uma conexão smtp por e-mail, e o smtp da VPS fica lento de tarde".
- **Lembretes repetidos.** A Clínica Movimento "ligou de novo reclamando que paciente recebeu o lembrete duas vezes, às vezes três". Marcos explicou que a execução seguinte "começa antes da anterior acabar e as duas pegam os mesmos agendamentos".

**Substituída pela [ADR-006](ADR-006-fila-no-redis-com-worker-dedicado.md) em 2020-02-12.** Na véspera, Rafael já tinha decidido tirar o envio de dentro do comando, e nesse dia o time fechou o que entraria no lugar: uma fila no Redis. Em 2020-02-17, Marcos avisou no Slack que a fila estava no ar, e o `lembretes:enviar` foi removido do repositório (`d79772d`).

## Needs Input

- **Alguma alternativa ao envio síncrono foi cogitada em 2019?** As fontes só mostram o comando já pronto e o aceite de Rafael. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Juliana Prado, que deixou em 2023-12-19. Sem saída registrada, Helena Duarte, CEO, participou do kickoff.
- **Por que a cada 10 minutos e com 24 horas de antecedência?** Os dois valores aparecem no anúncio de Juliana, sem explicação. Perguntar a Juliana Prado ou, sobre o que foi combinado com as clínicas parceiras, a Helena Duarte.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: anúncio e aceite do envio síncrono (2019-06-03, 15:40 e 15:42), **que sustentam a data desta ADR**; problemas relatados (2020-02-11, 09:14 a 09:22); substituição (2020-02-12 10:25); saída de Rafael (2024-06-28 17:00).
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: escopo do MVP, SMTP, comando no cron e divisão de responsabilidades.
- `docs/ARQUITETURA.md`, de julho de 2019: funcionamento dos lembretes.
- `contexto/slack/geral.md`: saída de Juliana (2023-12-19 17:30).

**Commits e arquivos**
- `2187466`, 2019-06-04: cria `app/Console/Commands/EnviarLembretes.php`, removido em 2020-02-17 (`d79772d`), e o agenda a cada 10 minutos em `app/Console/Kernel.php`.
- `48fa4b5`, 2019-06-25: `scripts/crontab`, com a chamada do agendador a cada minuto, removido em 2021-06-08 (`cad4e26`).
- `d79772d`, 2020-02-17: troca o `lembretes:enviar` pelo `lembretes:enfileirar`.
