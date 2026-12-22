# ADR-002: Monólito Laravel com telas em Blade

- **Status:** Accepted
- **Data:** 2019-04-02
- **Decisores:** Helena Duarte, Rafael Lima e Juliana Prado (participantes do kickoff; a ata não diz quem propôs)
- **Relações:** nenhuma

## Contexto e problema

Em abril de 2019, o Horalis ainda ia ser construído. Helena, a CEO, tinha combinado o escopo do MVP com três clínicas parceiras: agenda por profissional, cadastro de pacientes, marcação pela recepção, lembrete por e-mail e um relatório mensal simples. O app para o paciente ficou fora.

O prazo era de três meses, com uso em produção no começo de julho. Segundo a ata, Helena o tratou como inegociável, porque a primeira mensalidade das parceiras começava a contar em julho. O desenvolvimento ficou dividido entre duas pessoas, Rafael e Juliana.

O kickoff técnico de 2019-04-02 precisava definir com que stack e em quantos projetos construir o sistema.

## Fatores de decisão

Os três são os "motivos registrados" na ata de 2019-04-02:

- **Experiência do time.** Rafael e Juliana dominam PHP e Laravel e já entregaram "projetos assim".
- **Prazo de três meses.** "Não há espaço para aprender stack nova nem para manter dois projetos (API + front)".
- **Telas simples.** As do MVP são formulários e listagens, "sem necessidade de interface muito dinâmica".

## Opções consideradas

As duas estão na ata de 2019-04-02, que não diz quem trouxe cada uma:

- **Monólito em PHP com Laravel**, com telas renderizadas no servidor em Blade. **Escolhida.**
- **Back-end em Node com uma SPA em React.**

## Decisão

Construir o Horalis como um monólito em PHP com Laravel, com as telas renderizadas no servidor em Blade e "sem front-end separado". Os motivos são os três fatores acima.

A ata registra também que, para Rafael, a alternativa "pode fazer sentido rever no futuro se houver app ou front mais rico, mas não agora".

## Prós e contras das opções

Tudo nesta seção vem da ata de 2019-04-02.

**Monólito Laravel com Blade**
- A favor: o time já domina PHP e Laravel.
- A favor: há um projeto só para manter, e não uma API e um front.
- A favor: atende às telas do MVP, que são formulários e listagens.
- Contra: Needs Input. A ata não lista nenhum.

**Node com SPA em React**
- A favor: Needs Input. Rafael só admitiu rever a opção se houvesse app ou front mais rico.
- Contra: ninguém do time tinha "experiência real com essa combinação".
- Contra: o prazo do MVP "não comporta a curva de aprendizado".

## Divergência entre fontes

**Quando a escolha foi feita**

- **Ata, 2019-04-02:** apresenta a stack como decidida na reunião e deixa como tarefa de Rafael "criar repositório, projeto Laravel e ambiente na VPS até 05/04".
- **Git, 2019-04-01:** na véspera, Rafael já tinha criado o projeto em Laravel 5.8 (`c5c258b`) e, no mesmo dia, removido o front-end que vinha no esqueleto, com a mensagem "vamos de blade puro" (`92b00f0`).

**Adotada: a ata.** Ela é a única fonte que registra a decisão com motivos, alternativa e participantes. Os commits mostram que o caminho já estava em uso na véspera, mas não que o time o tivesse discutido (Needs Input).

## Consequências

### Positivas

- **MVP no ar no prazo.** Em 2019-07-01, Rafael escreveu no Slack: "MVP no ar pras três parceiras". Nenhuma fonte atribui o resultado à stack.
- **Sem front-end separado nem build de JavaScript.** O layout do painel, de 2019-04-04 (`5a498bb`), usa Blade e um CSS simples, e o `docs/ARQUITETURA.md` descreve o sistema assim em julho de 2019. As telas continuam em `resources/views`, inclusive a da lista de espera, de 2023-08-10 (`9a2bd0e`).
- **A API do app coube no mesmo projeto.** Em 2021-02-17, Rafael definiu no Slack que "a api mora no mesmo monolito, em routes/api.php". O formato dela é assunto da [ADR-009](ADR-009-api-rest-com-versao-na-url.md).

### Negativas

- **O app do paciente não tinha API para usar.** Em 2021-02-17, ao fechar o escopo do app, Beatriz Nogueira escreveu: "vou precisar de uma API. hoje tudo é Blade, né?". Os endpoints foram criados a partir de 2021-03-04 (`e75f608`).

**Plano que não saiu.** O `docs/ARQUITETURA.md` planejava "separar a agenda num microsserviço em 2020, quando o número de clínicas justificar". O histórico do repositório não mostra essa separação, e a agenda segue no monólito (Needs Input).

## Needs Input

- **A stack foi discutida antes do commit de 2019-04-01?** O repositório já trazia Laravel e Blade na véspera do kickoff, e nenhuma fonte registra conversa anterior. Perguntar a Rafael Lima, autor dos commits, que deixou a empresa em 2024-06-28, ou a Helena Duarte, que estava na reunião.
- **A escolha foi revista quando o app surgiu, em 2021?** Era a condição citada por Rafael em 2019. O Slack de 2021-02-17 mostra só a API indo para o monólito, sem mencionar Node, React ou revisão da stack. O `docs/ARQUITETURA.md` já previa o app em 2019, com uma API GraphQL. Perguntar a Rafael Lima ou a Beatriz Nogueira, que fechou com ele o escopo do app.
- **Por que o microsserviço de agenda planejado para 2020 não saiu?** O plano dependia do número de clínicas, e nenhuma fonte diz se ele foi avaliado ou descartado. Perguntar a Rafael Lima, autor do documento, ou a Marcos Teixeira, que já participava das discussões de arquitetura em 2020.
- **Que limites do monólito e que vantagens de Node com React foram discutidos?** A ata só traz os motivos a favor de um e contra o outro. Perguntar a Rafael Lima ou a Helena Duarte.

## Evidências

**Rastros**
- `contexto/atas/2019-04-02-kickoff-tecnico.md`: escopo, prazo, decisão, motivos e alternativa. **Sustenta a data desta ADR.**
- `docs/ARQUITETURA.md`: descrição do monólito em julho de 2019 e plano do microsserviço, presente desde a primeira versão (`fd9a487`, 2019-06-14).
- `contexto/slack/arquitetura.md`: MVP no ar (2019-07-01 09:00) e API no monólito (2021-02-17, 10:00 a 10:03).
- `contexto/slack/geral.md`: saída de Rafael (2024-06-28 16:50).

**Commits e arquivos**
- `c5c258b`, 2019-04-01: projeto inicial em Laravel 5.8, em `composer.json`.
- `92b00f0`, 2019-04-01: remove o front-end do esqueleto, inclusive `resources/js/app.js` e `resources/js/components/ExampleComponent.vue`.
- `5a498bb`, 2019-04-04: layout do painel, em `resources/views/layouts/painel.blade.php` e `public/css/painel.css`.
- `e75f608`, 2021-03-04: login do paciente, primeiro endpoint da API, em `routes/api.php`.
- `9a2bd0e`, 2023-08-10: `resources/views/lista-espera/index.blade.php`.
