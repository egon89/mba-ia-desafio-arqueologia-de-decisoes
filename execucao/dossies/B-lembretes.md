# Dossiê B: lembretes, filas, canais e funcionalidades ligadas a eventos

Fontes: fork em `683762f`. Abreviações: `arq` = `contexto/slack/arquitetura.md`; `geral` = `contexto/slack/geral.md`; `ata-2019` = `contexto/atas/2019-04-02-kickoff-tecnico.md`; `ata-2022` = `contexto/atas/2022-05-20-reuniao-tenancy.md`; `doc-2019` = `docs/ARQUITETURA.md`; `postmortem` = `docs/postmortems/2022-04-12-deploy-travado.md`. O número após `:` é a linha.

Convenções: **[código]** é leitura direta do código ou do diff, e **[rastro]** é o que alguém escreveu. O que é dedução minha está marcado como **[dedução]** e não deve entrar em ADR como fato. O export de `geral` começa em 2022 (`geral:1`); a falta de menção anterior a isso não prova nada.

## 1. Resumo das decisões

| Hipótese | Decisão | Data proposta | Veredito |
|---|---|---|---|
| 5 | Lembrete síncrono por comando agendado | 2019-06-03 | confirmada; Superseded pela 6 |
| 6 | Fila Redis com worker dedicado | 2020-02-12 | confirmada, inclusive as alternativas rejeitadas |
| 7 | Interface `CanalLembrete` | 2020-03-10 | confirmada como decisão separada da 8 |
| 8 | SMS via Twilio | 2020-03-10 | confirmada; nenhum outro provedor nas fontes |
| 16 | WhatsApp Cloud API principal, SMS de fallback | 2023-09-12 | confirmada; piloto sem rastro no código |

Trava contra duplicados: parte da decisão 6 (combinada na mesma conversa, `arq:34-35`), não uma ADR própria. Opt-in: regra da decisão 16 (`geral:86`). Os demais itens estão na seção 7.

## 2. Hipótese 5: lembrete síncrono por comando agendado

- **Enunciado:** enviar os lembretes de dentro de um comando Artisan chamado pelo agendador a cada 10 minutos, com envio síncrono por e-mail (SMTP).
- **Primeira menção:** `ata-2019:50`, 2019-04-02: "Lembretes: comando agendado no cron (detalhes com a Juliana)." e `ata-2019:49`: "Envio de e-mail: SMTP do provedor da VPS por enquanto." O escopo pede "lembrete do atendimento para o paciente por e-mail" (`ata-2019:25`).
- **Data proposta:** 2019-06-03. É quando o caráter síncrono é aceito: "boa. por enquanto síncrono mesmo, são 3 clínicas" (Rafael, `arq:8`). Em 2019-04-02 só o comando no cron estava definido.
- **Commits:**

| Hash | Data | Autor | Conteúdo |
|---|---|---|---|
| `2187466` | 2019-06-04 | Rafael Lima | cria `app/Console/Commands/EnviarLembretes.php`, `app/Mail/LembreteConsulta.php`, a view `resources/views/emails/lembrete.blade.php` e a coluna `lembrete_enviado_em`; `app/Console/Kernel.php` agenda `everyTenMinutes()`, sem `withoutOverlapping` |
| `48fa4b5` | 2019-06-25 | Rafael Lima | `scripts/crontab`: `schedule:run` a cada minuto |
| `4115d91` | 2019-07-05 | Juliana Prado | filtra `status = AGENDADO` |
| `136dc02` | 2019-09-18 | Juliana Prado | `tests/Feature/LembretesTest.php` |
| `d79772d` | 2020-02-17 | Marcos Teixeira | apaga o comando (fim da decisão) |

- **Motivo:** só a escala, "são 3 clínicas" (`arq:8`). `doc-2019:49-51` descreve o funcionamento e não acrescenta motivo.
- **Alternativas:** nenhuma citada para o envio síncrono. Needs Input.
- **Consequências observadas:**
  - Positiva: "eram 3 clínicas e rodava em 20 segundos" (Juliana, `arq:15`).
  - Negativa: paciente recebeu o lembrete "duas vezes, às vezes três" (`arq:12`); a execução "levou 14 min pra rodar" (`arq:13`) e a seguinte "começa antes da anterior acabar e as duas pegam os mesmos agendamentos" (`arq:14`).
  - Causa citada: "o envio é síncrono, uma conexão smtp por e-mail, e o smtp da VPS fica lento de tarde" (`arq:16`).
- **HEAD:** não existe mais. O que sobrou é o intervalo de 10 minutos (`app/Console/Kernel.php:15`) e a coluna `lembrete_enviado_em`.
- **Relações:** superseded by 6; depends on hospedagem em VPS (cron e SMTP da VPS).
- **Needs Input:** por que 10 minutos e por que 24 horas de antecedência; se fila foi cogitada em 2019.
- **Divergências:**
  1. A ata atribui os lembretes à Juliana (`ata-2019:50` e `:71`), e é ela quem anuncia "lembrete por e-mail pronto" em 2019-06-03 (`arq:7`). Em 2020-02-11 ela repete a autoria: "quando eu escrevi isso eram 3 clínicas" (`arq:15`). O commit `2187466`, porém, é do Rafael, do dia seguinte ao anúncio. O dossiê registra as duas coisas e não escolhe um autor.
  2. `4115d91` diz "nao mandar lembrete pra agendamento cancelado", mas o filtro aceita só `AGENDADO` e também exclui **confirmados**, status que já existia (`a465cf8`). Corrigido só em `c068e49` (2025-04-15).

## 3. Hipótese 6: fila Redis com worker dedicado

- **Enunciado:** tirar o envio do comando agendado; o comando só seleciona e despacha um job por lembrete para uma fila no Redis, consumida por um worker separado.
- **Primeira menção:** 2020-02-11, "fila? o laravel já tem tudo pronto pra isso" (Marcos, `arq:20`).
- **Data proposta:** 2020-02-12: "fechado: redis + worker dedicado. o comando vira `lembretes:enfileirar`, só seleciona o que tem que sair e despacha um job por lembrete" (Rafael, `arq:31`).
- **Commits:**

| Hash | Data | Autor | Conteúdo |
|---|---|---|---|
| `e4cf1d5` | 2020-02-12 | Marcos Teixeira | serviços `redis` e `worker` em `docker-compose.yml` (`queue:work redis --queue=notificacoes,default --tries=5`); `scripts/supervisor/horalis-worker.conf`; `queue:restart` no deploy |
| `2fb26b9` | 2020-02-13 | Marcos Teixeira | `app/Jobs/EnviarLembreteAgendamento.php` (`$tries = 5`, `$timeout = 120`, fila `notificacoes`); driver padrão vira `redis` em `config/queue.php`; pacote predis |
| `d79772d` | 2020-02-17 | Marcos Teixeira | `app/Console/Commands/EnfileirarLembretes.php` substitui o comando antigo; entra `withoutOverlapping()` |
| `6252025` | 2020-02-19 | Marcos Teixeira | tabela `failed_jobs` |
| `8142e75` | 2020-02-27 | Juliana Prado | trava com `Cache::add` por clínica e agendamento, validade de 1 hora |

- **Motivo:** acabar com duplicação e lentidão. `withoutOverlapping` sozinho "resolve a duplicação, não o tempo" (Juliana, `arq:18`). "então vamos tirar o envio de dentro do comando, e o withoutOverlapping entra junto" (Rafael, `arq:19`). Fila própria: "separa da default pq vai ter outras coisas lá" (`arq:32`). Redis: "é leve" (`arq:30`).
- **Alternativas e por que caíram:**
  - Só `withoutOverlapping`: os lembretes atrasam (`arq:18`).
  - Driver `database`: a favor, "é o mais fácil, não precisa subir nada novo" (`arq:24`). Contra, "o worker fica fazendo polling e lock na tabela jobs o tempo todo, isso pesaria no Postgres, que já fica apertado na VPS de tarde" (`arq:25`) e "a dúvida de em qual schema essa tabela ficaria" (`arq:26`).
  - SQS: "seria legal mas a gente nem tá na aws" (`arq:27`); "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê" (`arq:28`).
- **Consequências observadas:**
  - Positivas: "o enfileirar tá rodando em 3 segundos agora" (`arq:43`); "nenhuma reclamação de duplicado desde ontem" (`arq:44`); no incidente de 2022, segundo o postmortem, "Os jobs de lembrete ficaram no Redis e puderam ser reprocessados" (`postmortem:68`; ver divergência 5).
  - Negativas: no mesmo incidente os jobs falharam para clínicas não migradas, com cerca de 1.900 lembretes atrasados e 300 não enviados (`postmortem:21`), e faltava procedimento para pausar o worker (`postmortem:74`). A causa raiz foi a migration, não a fila. Em 2024-03-11 houve "job de lembrete preso e alguns repetidos" (`arq:162`).
  - Redis virou infraestrutura reaproveitada: sessões foram para ele em 2021 porque "a gente já tem no ElastiCache" (`arq:122`).
- **HEAD:** em vigor. `config/queue.php:16` e `:65-72`; `docker-compose.yml:40-42` e `:63-69`; `app/Console/Kernel.php:15`; `app/Console/Commands/EnfileirarLembretes.php:25-37` (seleção e trava); `app/Jobs/EnviarLembreteAgendamento.php:13-39`.
- **Relações:** supersedes 5; relates to hospedagem em VPS (o Redis sobe em contêiner nela, `arq:29`, e o Postgres "já fica apertado na VPS de tarde", `arq:25`) e schema por clínica (a dúvida sobre onde ficaria a tabela de jobs pesou contra o driver `database`, `arq:26`); relates to sessões no Redis (`arq:122`), migração para a AWS (ElastiCache, `arq:105`) e scheduler em contêiner (`d93c79b`). O ajuste de `83763e2` afina parâmetros sem mudar a decisão.
- **Needs Input:**
  - O SQS seria revisto na ida para a AWS (`arq:28`), que ocorreu em 2021 (`arq:105`). Nenhuma fonte registra essa revisão.
  - Que "outras coisas" iriam para a fila. No HEAD só `EnviarLembreteAgendamento` implementa `ShouldQueue`.
  - Por que a trava, pedida em 12/02, só entrou em 27/02, e por que dura 1 hora.
  - Se a ação "Pausar o worker automaticamente durante deploys com migration de tenant" (Marcos, prazo 2022-04-29, `postmortem:83`) foi feita. Nenhum commit a implementa, mas a pipeline de deploy não está no repositório. O `tenants:migrate` deixou de existir em `827b1b7` (2022-06-28).
- **Divergências:**
  1. **Supervisor.** Slack: "worker rodando no container `worker`, com supervisor reiniciando se cair" (`arq:42`). Código: o serviço `worker` do compose roda `queue:work` direto, sem supervisor nem política de restart; a configuração versionada era do host ("worker da fila de lembretes na VPS (/etc/supervisor/conf.d/horalis-worker.conf)"), apontando para /var/www/horalis. Ela foi apagada em `cad4e26` (2021-06-08). Na VPS, de 2020 a 2021, não dá para saber qual arranjo valia: Needs Input. Na AWS a dúvida não existe: em abril de 2022 havia "Um contêiner de worker para as filas" (`postmortem:29`).
  2. **Ordem dos fatos.** "fila no ar" às 09:40 e "o enfileirar tá rodando em 3 segundos" às 11:20 de 2020-02-17 (`arq:42-43`), mas `d79772d`, que cria o comando, é das 16:10 do mesmo dia.
  3. **Trava.** O alívio relatado em 18/02 (`arq:44`) é anterior à trava (`8142e75`, 27/02). Não atribuir o resultado a ela.
  4. **Tenant no job.** O job de 2020 levava `tenantId` e `agendamentoId`. A `ata-2022:52` previa "os jobs carregam o `tenant_id` no payload"; `827b1b7` (2022-06-28) fez o oposto e deixou só `agendamentoId`. Motivo não registrado.
  5. **Onde ficaram os jobs de 12/04/2022.** O postmortem diz que ficaram no Redis (`postmortem:68`), mas também que os "jobs falhos" foram "reenviados com `queue:retry`" (`postmortem:50`). Esse comando lê os jobs falhos, que `config/queue.php` manda guardar na tabela `failed_jobs`, no banco (criada em `6252025`; no HEAD, `config/queue.php:103-107`). A frase do Redis só pode valer para os jobs ainda não processados, como os que esperaram com o worker pausado (`postmortem:48`) **[dedução]**.
- **Detalhe:** a trava usa o cache padrão, que era arquivo até `4e96d46` (2021-08-17) e Redis desde então.

## 4. Hipótese 7: interface `CanalLembrete`

- **Enunciado:** o job de lembrete depende de uma interface de canal, e cada meio de envio é uma implementação dela.
- **Primeira menção e data proposta:** 2020-03-10: "então o job não chama o Twilio direto. cria uma interface `CanalLembrete` com `enviar($paciente, $mensagem)`, e o e-mail vira só uma implementação dela" (Rafael, `arq:56`).
- **Commits:**

| Hash | Data | Autor | Conteúdo |
|---|---|---|---|
| `850b301` | 2020-03-10 | Rafael Lima | `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/EmailCanal.php`, bind em `app/Providers/AppServiceProvider.php`; o job recebe a interface; apaga o Mailable e a view de e-mail |
| `8e6ba6a` | 2020-07-08 | Marcos Teixeira | `app/Lembretes/Canais/LogCanal.php`, para desenvolvimento |
| `16d93d2` | 2023-09-12 | Marcos Teixeira | acrescenta `aceita()` ao contrato; `app/Lembretes/CanalComFallback.php` e `app/Lembretes/FabricaDeCanais.php` |

- **Motivo:** "um dia vai ter WhatsApp, deixa preparado" (Helena, `arq:55`); "quando vier whatsapp é só mais uma" (Rafael, `arq:57`).
- **Alternativas:**
  - O job chamar o Twilio direto: afastada na própria decisão (`arq:56`).
  - Canal escolhido por clínica: "e quem escolhe o canal? a clínica nas configurações?" (Juliana, `arq:58`), adiada com "por enquanto simples: um canal pra todo mundo, configurado no .env" (`arq:59`).
- **Consequências observadas:** "entrou como mais uma implementação do `CanalLembrete` [...] quase não mexemos no job" (Marcos, `geral:90`); "a interface de 2020 se pagou" (Juliana, `geral:91`). O git confirma: `174d1ba` e `16d93d2` não tocam no job. Negativa: nenhuma relatada, Needs Input.
- **HEAD:** em vigor. `app/Lembretes/CanalLembrete.php:7-14`; bind em `app/Providers/AppServiceProvider.php:19`; injeção em `app/Jobs/EnviarLembreteAgendamento.php:28`.
- **Relações:** depends on 6, porque quem chama a interface é o job da fila (`arq:56`, `850b301`); relates to 8 e 16, que se apoiam nela.
- **Needs Input:** por que nunca houve configuração por clínica.
- **Divergência:** a assinatura do Slack tem só `enviar`; o commit já nasce com `nome()`, e o contrato ganhou `aceita()` em 2023. A previsão "quando vier whatsapp é só mais uma" foi quase exata: o contrato também mudou.

## 5. Hipótese 8: SMS via Twilio

- **Enunciado:** enviar os lembretes por SMS usando o Twilio como provedor externo.
- **Primeira menção e data proposta:** 2020-03-10: "vamos de SMS" (`arq:53`) e "provedor externo, não vou inventar nada. olhei o Twilio, API simples e tem número brasileiro" (Rafael, `arq:54`).
- **Commits:**

| Hash | Data | Autor | Conteúdo |
|---|---|---|---|
| `8aad430` | 2020-03-12 | Marcos Teixeira | `app/Lembretes/Canais/SmsTwilio.php` e `config/lembretes.php`, **com padrão ainda `email`** |
| `ecca671` | 2020-03-16 | Marcos Teixeira | padrão vira `sms`; `LEMBRETES_CANAL=sms` em `.env.example` |
| `4c4d6a8` | 2020-05-06 | Marcos Teixeira | `tests/Unit/SmsTwilioTest.php` (apagado em `9e96e89`) |
| `13eb367` | 2020-09-09 | Marcos Teixeira | `app/Lembretes/Telefone.php`: assume DDD 11 quando falta |
| `9e96e89` | 2023-07-13 | Beatriz Nogueira | troca o cliente Guzzle pelo `Http` do Laravel, com `throw()` |

- **Motivo:** "paciente não lê e-mail" (Helena, `arq:46`); "faltas subiram pra 22% em fevereiro" na Odonto Vila Mariana (`arq:47`); "ficar só no e-mail não resolve as faltas" (Rafael, `arq:53`).
- **Alternativas:**
  - Manter e-mail e melhorar texto e horário, com envio 24h e 2h antes (`arq:51`): "o paciente não abre o e-mail, não é questão de horário" (`arq:52`).
  - WhatsApp já em 2020: "whatsapp oficial hoje é bem burocrático. sms dá pra fazer rápido" (`arq:50`).
  - Outros provedores de SMS: **nenhum aparece em rastro ou commit.** Needs Input.
- **Consequências observadas:**
  - Positiva: em produção **nas 3 parceiras** seis dias depois da decisão (`arq:65`). Nenhuma fonte confirma a expansão às demais clínicas.
  - Negativas: "é caro por mensagem e paciente lê muito menos que whatsapp" (Rafael, `geral:94`); instabilidade do provedor, "Twilio estourando timeout direto" (`arq:162`); telefone sem DDD exigiu correção (`13eb367`).
- **HEAD:** em vigor como segundo canal. `app/Lembretes/Canais/SmsTwilio.php:10-38`; `config/lembretes.php:7` e `:17-22`.
- **Relações:** depends on 7; amended by 16, que rebaixa o SMS de canal único a fallback.
- **Needs Input:** comparação de provedores; custo exato (em 2020-03-11 Marcos respondeu só "uns centavos, te mando a planilha", `arq:64`, e ela não foi exportada); data em que as demais clínicas passaram para SMS; efeito do SMS sobre as faltas em 2020.
- **Divergência:** "SMS em produção nas 3 parceiras primeiro. o resto na semana que vem" (`arq:65`), mas o código só tem um canal **global** (`config('lembretes.canal')`), coerente com "um canal pra todo mundo" (`arq:59`). Não há seleção por clínica em commit nenhum. Como o recorte foi feito é Needs Input.

### Interface e Twilio: uma decisão ou duas?
Duas. Têm mensagens próprias (`arq:53-54` e `arq:56-57`), motivos diferentes (reduzir faltas; deixar preparado para o WhatsApp), autores e commits diferentes (`850b301`, Rafael; `8aad430`, Marcos) e destinos diferentes: em 2023 o papel do SMS mudou e a interface permaneceu. A favor de juntar há só a mesma conversa no mesmo dia.

## 6. Hipótese 16: WhatsApp principal, SMS de fallback

- **Enunciado:** enviar lembretes pela WhatsApp Cloud API da Meta, sem intermediário, a pacientes que aceitaram, e cair para SMS quando não houver aceite ou o envio falhar.
- **Primeira menção:** desejo em 2020-03-10 ("muitas pedem WhatsApp", `arq:49`). Como decisão, só no anúncio de 2023-09-12.
- **Data proposta:** 2023-09-12: "a partir de hoje o WhatsApp é o canal principal dos lembretes em todas as clínicas. SMS fica de fallback" (Rafael, `geral:85`). A decisão de fato é anterior, porque houve piloto em julho e agosto, mas nenhuma fonte a data.
- **Commits:**

| Hash | Data | Autor | Conteúdo |
|---|---|---|---|
| `174d1ba` | 2023-09-05 | Marcos Teixeira | `app/Lembretes/Canais/WhatsAppCloud.php` e bloco `whatsapp` na configuração; ainda não ligado |
| `e1dc55f` | 2023-09-06 | Beatriz Nogueira | coluna `aceita_whatsapp`, padrão `false`, e caixa no cadastro |
| `16d93d2` | 2023-09-12 | Marcos Teixeira | `canais => ['whatsapp', 'sms']`, `CanalComFallback`, `FabricaDeCanais`; remove `LEMBRETES_CANAL` |
| `0e38e8f` | 2023-09-19 | Marcos Teixeira | testes do fallback |

- **Motivo:** "números do piloto (40 clínicas, julho e agosto): faltas caíram de 18% pra 11%" (`geral:87`). Aceite: "o whatsapp só vai pra paciente com `aceita_whatsapp` marcado. sem aceite, ou se a mensagem falhar, sai SMS como antes" (`geral:86`).
- **Alternativas e por que caíram:**
  - Ficar só no SMS: "o SMS é o 18% do piloto. é caro por mensagem e paciente lê muito menos que whatsapp" (Rafael, `geral:94`).
  - BSP: "olhamos dois BSPs. cobram por mensagem em cima do que a meta já cobra, e seria mais um intermediário guardando dado de paciente" (Juliana, `geral:96`).
  - A favor da Cloud API: "template aprovado no gerenciador da Meta e uma chamada HTTP por lembrete" (`geral:97`).
- **Consequências observadas:** positivas, a queda de 18% para 11% **nas clínicas do piloto** (ressalva do próprio Rafael, `geral:100`) e job quase intocado (`geral:90`). Negativas: nenhuma relatada, Needs Input.
- **HEAD:** em vigor. `config/lembretes.php:7-15`; `app/Lembretes/Canais/WhatsAppCloud.php:19-22` (aceite) e `:32-51` (chamada); `app/Lembretes/CanalComFallback.php:36-59`; `app/Http/Controllers/PacienteController.php:52` e `:61`. O driver padrão dos dois canais é `log`; os valores de produção não estão no repositório.
- **Relações:** amends 8; depends on 7.
- **Needs Input:** quem decidiu e quando começou o piloto; nomes e preços dos dois BSPs; como o aceite foi colhido no piloto e na base existente; números após a adoção geral; quem mantém o template.
- **Divergências:**
  1. **Piloto sem código.** A busca por "whats" em todo o histórico, fora de `contexto/`, começa em `174d1ba`, 2023-09-05. Nada em julho ou agosto, nem seleção por clínica em momento algum.
  2. **Anúncio antes do commit.** O anúncio é das 10:00 e Marcos descreve a cadeia pronta às 10:05 (`geral:90`); `16d93d2` é das 16:00.
  3. **Aceite de quem já era paciente.** O campo nasce `false` e só é gravado no cadastro (`PacienteController::store`). Nem em `16d93d2` nem no HEAD há rota de edição de paciente. Pelo código, paciente antigo recebe SMS até alguém mudar o dado por fora, o que contrasta com "canal principal [...] em todas as clínicas".
  4. **Aceite no app.** "no app entra na próxima versão" (`geral:92`). A API do HEAD não tem `aceita_whatsapp`.
  5. **Alcance do "falhar".** O fallback reage só a exceção na chamada HTTP. Não há webhook nem consulta de entrega, então mensagem aceita pela Meta e não entregue não gera SMS.

## 7. Candidatos descartados

Critério: "Os 3 Es neste trabalho", em `execucao/PLANO.md`. **Estrutural** muda componentes, fronteiras, dados ou integrações, e custa caro desfazer. **Evidente**: as fontes mostram que alguém escolheu um caminho; falta de motivo não reprova. **Estável**: vigorou de fato.

| Candidato | Evidência | E que falha |
|---|---|---|
| Busca com Scout e Meilisearch | `a08461f`, `0494bd3`, `8629f57`; reverts `a9de541`, `307e564`, `c99efbb`; `geral:65-81` | **Estável**: teste revertido em 2023-06-06 |
| Remoção do código de e-mail | `5b4aca3`, `9ca4b39` | **Estrutural**: só apaga código já inalcançável; nenhum componente em uso muda |
| Timeout, tries e backoff | `83763e2`; `arq:162-169` | **Estrutural**: ajuste de parâmetros da decisão 6, reversível em poucas linhas |
| Hotfix de fuso | `81c9949`; `geral:25-42` | **Estrutural**: correção de defeito |
| Evento de status e listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | **Estrutural**: um evento interno com dois listeners síncronos, um que só escreve log e outro que marca registro e escreve log; não cria fronteira nem integração |
| Lista de espera | `7af58ab`, `9a2bd0e`, `92c28b7`, `3f24942` | **Estrutural**: funcionalidade do painel, com uma tabela própria e sem integração |
| Relatório de faltas | `da7e7f6`, `c9c0c54`, `db89af8` | **Estrutural**: um comando que só lê dados existentes |
| Serviço de disponibilidade | `e3b2252`, `a09664a`, `8cd4f7d` | **Estrutural**: reúne numa classe regras que estavam em controllers do mesmo monólito; não muda componente, dado nem integração |
| Trava contra duplicados | `8142e75`; `arq:34-35` | **Estrutural** sozinha: é parte da decisão 6 |
| Lembrete para confirmados | `c068e49` | **Estrutural**: correção de regra |
| Teleconsulta | `e28ebbc`, `f6926c7`, `b753a26` | **Estrutural**: um campo opcional com link digitado pela recepção; sem integração com serviço de vídeo |
| Canal log em desenvolvimento | `8e6ba6a` | **Estrutural**: conveniência de desenvolvimento |

### Scout e Meilisearch
- Motivo do teste: "se a recepção digita o nome com erro ou sem acento não acha" (`geral:65`). Condição: "é teste. duas semanas e a gente decide" (`geral:71`).
- Durante o teste, o índice de uma clínica ficou desatualizado após um reinício (`geral:74-75`).
- Motivo da saída: "é mais um serviço pra manter (índice, reindexação quando falha, backup, alerta), e pro volume atual a diferença foi pequena" (`geral:77`); "a maior clínica tem uns 30 mil pacientes. a busca de hoje no banco dá conta" (`geral:78`).
- Resultado líquido zero: `git diff a08461f^ c99efbb` é vazio. O HEAD usa `ilike` (`app/Http/Controllers/PacienteController.php:18`). A queixa original segue sem solução registrada.
- Os números prometidos (`geral:72`) não foram exportados.

### Timeouts
Antes: job com `$timeout = 120` e `$tries = 5`, worker sem `--timeout`. Depois: `$timeout = 30`, `$tries = 3`, `$backoff = [30, 120, 300]`, worker `--tries=3 --timeout=60`. Slack (`arq:164-165`) e `83763e2` batem em todos os valores. `retry_after` é 90 desde `c5c258b`, confirmando `arq:167`. Portanto, de 2020 a 2024 o job podia durar mais (120 s) que o `retry_after` (90 s). A explicação do Thiago cita só o timeout do worker (`arq:163`); qual dos dois causou as repetições não dá para confirmar pelo repositório.

### Hotfix de fuso
- Origem confirmada em `827b1b7`, que trocou `now()` do PHP por `whereRaw("inicio between now() and now() + interval '24 hours'")`, como dito em `geral:32-33`.
- O mesmo commit apagou `tests/Feature/LembretesTest.php`. O comando ficou sem teste até `81c9949` criar `tests/Feature/Lembretes/EnfileirarLembretesTest.php`.
- Correção: "o 'agora' é calculado em PHP no fuso de cada clínica" (`geral:37`), confirmado no diff. No HEAD, `Tenant::agora()`.
- Imprecisão menor: "o teste roda com relógio fixo" vale para dois dos três testes; o de duplicidade usa o relógio real.

### Lista de espera: o que `AvisarListaEspera` faz
Quando um agendamento passa a **cancelado**, busca entradas da mesma clínica, com a mesma data desejada, ainda sem `avisado_em`, e com o mesmo profissional ou sem profissional. Para **todas** elas grava `avisado_em` e escreve uma linha de log (`app/Listeners/AvisarListaEspera.php:16-38`). **Não envia nada**: não usa `CanalLembrete`, fila nem e-mail.
- A mensagem de `3f24942` ("avisa a lista de espera") e a coluna "Avisado" da tela afirmam mais do que o código faz.
- O serviço desejado não entra no filtro. O listener é síncrono.
- Não há tela nem rota para incluir alguém na lista: só `GET /lista-espera` (`routes/web.php:39`). A única criação está em `database/seeders/ClinicaBemEstarSeeder.php:104`.
- Nenhum teste cobre o listener. Se o envio ficou planejado é Needs Input.

### Evento, relatório e disponibilidade
- `AgendamentoStatusAlterado` sai de `Agendamento::alterarStatus()` (`app/Models/Agendamento.php:75-87`), chamado pelo painel e pela API (cancelar e reagendar). Criar agendamento não dispara evento.
- `db89af8` diz que o relatório "contava cancelados". O filtro novo (`REALIZADO` e `FALTOU`) tira também agendados e confirmados do total.
- `e3b2252` reúne regras duplicadas em controllers. `8cd4f7d` se chama refactor, mas **muda comportamento**: marcar fora da agenda passa a responder 422.

### Teleconsulta
Campo opcional `link_teleconsulta` no agendamento (`e28ebbc`, 2020-03-24), exibido na agenda (`f6926c7`) e acrescentado ao texto do lembrete (`b753a26`, 2020-04-02). No HEAD: `app/Http/Controllers/AgendamentoController.php:39` e `app/Jobs/EnviarLembreteAgendamento.php:52-54`. Nenhum rastro a menciona.

### Citado e não encontrado
"PR de push notification do app? toca só na api" (Beatriz, 2021-11-03, `arq:136`). Não há commit nem código de push além do que vem com o framework. Needs Input: foi mesclado?

## 8. Saída do e-mail: as três etapas

| Etapa | Commit | O que muda | Motivo registrado? |
|---|---|---|---|
| Deixa de ser o canal em uso | `ecca671`, 2020-03-16 | padrão passa de `email` para `sms` | **Sim**, da decisão de 2020-03-10 (`arq:46-53`) |
| Fica inalcançável | `16d93d2`, 2023-09-12 | some a opção `LEMBRETES_CANAL`; a fábrica só conhece `whatsapp` e `sms` | Só o da decisão 16; o e-mail não é citado |
| Código apagado | `5b4aca3`, 2023-12-05 | remove `app/Lembretes/Canais/EmailCanal.php` | **Não.** Needs Input |

- `8aad430` **não** é a troca: ele mantém `email` como padrão.
- A produção mudou por `.env`, que não é versionado. O Slack confirma só as 3 parceiras em 2020-03-16 (`arq:65`).
- Mailhog saiu em `9ca4b39` (2024-06-11), também sem motivo registrado.
- Restam no HEAD `config/mail.php` e `MAIL_MAILER=log` (`.env.example:30`), sem uso pelos lembretes.
- **Sugestão:** contar a troca de canal na ADR do SMS e a remoção como descartado.

## 9. Observações do HEAD para o dossiê D (riscos, não ADR)

Tudo aqui é leitura de código ou **[dedução]**; nenhum rastro relata ocorrência.
- `lembrete_enviado_em` é gravado depois do envio (`app/Jobs/EnviarLembreteAgendamento.php:36-38`). Uma falha entre os dois passos permite reenvio.
- Se a chamada à Meta expirar depois de aceita, o SMS também sai: `CanalComFallback` trata qualquer exceção como falha.
- `LogCanal` grava telefone e mensagem no log (`app/Lembretes/Canais/LogCanal.php:25-29`), e `log` é o driver padrão se a variável faltar.
- `EnviarLembreteAgendamento` busca o agendamento sem contexto de tenant; o `TenantScope` não filtra nesse caso.
- `$backoff` tem três valores para três tentativas; pelo comportamento conhecido do Laravel, o terceiro não seria usado.

## 10. Needs Input, em ordem de importância

1. Como o piloto do WhatsApp rodou sem código no repositório, e como o aceite foi colhido.
2. Outros provedores de SMS foram avaliados?
3. O SQS foi reavaliado na ida para a AWS?
4. Por que o código de e-mail foi removido em dezembro de 2023?
5. Como o SMS foi liberado para só 3 clínicas com configuração global?
6. Na VPS (2020 a 2021), o worker rodava em contêiner, sob supervisor no host, ou ambos?
7. A lista de espera deveria enviar mensagem?
8. Por que o `tenant_id` saiu do payload do job, contra a ata de 2022?
