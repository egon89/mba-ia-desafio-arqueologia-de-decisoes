# ADR-012: Anexos em bucket privado no S3

- **Status:** Accepted
- **Data:** 2021-08-10
- **Decisores:** Rafael Lima (decidiu); Thiago Fonseca (assumiu o bucket, a role, o disco e a cópia dos arquivos); Juliana Prado (identificou a causa e assumiu o código); Marcos Teixeira (trouxe e reproduziu o problema)
- **Relações:**
  - depends on [ADR-011](ADR-011-migracao-da-producao-para-a-aws.md)
  - relates to [ADR-013](ADR-013-sessoes-do-painel-no-redis.md)

## Contexto e problema

Os anexos dos agendamentos, como exames e documentos enviados pela recepção, ficavam no disco local do servidor, em storage/app/anexos. Juliana criou esse armazenamento em 2019-06-07 (`33e9bfb`), quando a produção era uma única VPS ([ADR-004](ADR-004-producao-em-uma-unica-vps.md)). O documento de arquitetura o descreve, mas nenhuma fonte registra o motivo da escolha.

Em 2021-08-10, Thiago contou no Slack que, no fim do dia anterior, tinha subido "a segunda instância da aplicação atrás do balanceador". Às 10:40, Marcos trouxe a reclamação da Clínica Movimento, repassada por Helena Duarte: "o anexo sumiu". O exame enviado de manhã "dá 404 quando abre", e ele reproduziu o erro "uma vez sim uma vez não".

Juliana explicou a causa: "upload caiu numa instância e o download na outra". Rafael mandou tirar a segunda instância "por enquanto", e Thiago voltou para uma só "até resolver".

## Fatores de decisão

Os dois vêm do Slack, em 2021-08-10:

- **O anexo precisa abrir em qualquer instância.** É o problema relatado por Marcos e explicado por Juliana.
- **O arquivo não pode ficar público.** Condição de Rafael, dita junto com a decisão: "o arquivo nunca fica público".

## Opções consideradas

- **Bucket privado no S3, com download por URL temporária.** Definida por Rafael. **Escolhida.**

Nenhuma outra opção foi registrada (Needs Input).

## Decisão

Guardar os anexos no S3 e entregá-los por um link que expira. Rafael definiu, às 11:05: "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo nunca fica público".

O combinado na mesma conversa inclui:

- um bucket "com bloqueio de acesso público e criptografia" e uma role para a aplicação "só com put/get nele", com Thiago;
- o código do upload e do download, com Juliana;
- o disco do S3, um S3 local no ambiente de desenvolvimento e um comando para copiar os anexos existentes, com Thiago.

**Depende da ADR-011, por inferência.** O S3 é um serviço da AWS, e a role da aplicação foi criada para esse bucket. A migração para a AWS tinha terminado em 2021-06-04, segundo Rafael. Nenhuma fonte declara a dependência.

A perda de sessão, discutida na mesma conversa e com a mesma causa, é tratada na [ADR-013](ADR-013-sessoes-do-painel-no-redis.md).

## Prós e contras das opções

**Bucket privado no S3, com download por URL temporária**
- A favor: atende à condição de Rafael, de que "o arquivo nunca fica público" (Slack, 2021-08-10). Nenhuma outra vantagem foi dita.
- Contra: Needs Input. Os efeitos vistos depois estão em Consequências.

## Divergência entre fontes

### O primeiro commit é anterior à decisão

O commit `72295a3`, que prepara o S3 local, é de 10:40. É o mesmo minuto em que Marcos relatou o problema e 25 minutos antes da decisão no Slack, às 11:05. Às 11:12, Thiago ainda falava desse trabalho como tarefa a assumir. Nenhuma fonte explica a diferença. **Adotado: o Slack**, onde a decisão está registrada. A data desta ADR não muda, porque tudo ocorreu no mesmo dia.

### Validade do link

Rafael disse "poucos minutos". O código fixou 10 minutos (`1eec607`, 2021-08-11), e o valor continua em `app/Anexos/ArmazenamentoAnexos.php`. **Adotado: o código**, que é a fonte do valor exato. O motivo do número é Needs Input.

## Consequências

### Positivas

- **Duas instâncias de volta.** Em 2021-08-18, Thiago informou: "anexos copiados (uns 41 mil arquivos), sessão no redis, duas instâncias de volta no balanceador". A mensagem cita junto a mudança das sessões ([ADR-013](ADR-013-sessoes-do-painel-no-redis.md)).
- **Anexos abrindo em qualquer instância.** No mesmo dia, Marcos escreveu: "testei upload e download alternando instância, tudo ok".
- **Disco local sem anexos.** Em 2021-08-19, depois de conferir as contagens, Juliana avisou: "conferido e apagado".

### Negativas

- **Cópia dos arquivos antigos.** A troca exigiu um comando próprio, que copiava cada arquivo e atualizava o caminho no banco (`220dd2e`). Ele e o disco local dos anexos saíram do código em 2022-08-09 (`d7a7363`).
- **Nome original fora do download.** Antes, o Laravel entregava o arquivo com o nome enviado pela recepção. Desde `1eec607`, o download redireciona para o arquivo no S3, gravado com um identificador gerado, e o link não informa o nome original. Ele continua no banco e nas telas. Nenhuma fonte consultada registra reclamação.
- **Tipo do arquivo não informado nos novos envios.** O código de 2021-08-11 não passava ao S3 o tipo do arquivo. O efeito no S3 não está registrado. A correção entrou em 2021-08-24 (`6ac7756`), sem registro de qual sintoma a motivou.
- **Um serviço a mais no desenvolvimento.** O ambiente local passou a ter um S3 simulado (`72295a3`) e um endereço separado para gerar os links (`1eec607`). A ferramenta usada foi trocada em 2025-07-08 (`23ac85a`), sem mudar a decisão.

**Mudança na entrega.** Antes, o Laravel conferia o login e entregava o arquivo. Desde `1eec607`, ele confere o login e redireciona, e o arquivo sai do S3 pelo link. O caminho de cada anexo passou a começar pela clínica.

**Proteção do bucket.** Em 2021-08-12, Thiago confirmou: "bucket e role prontos em produção". A mensagem não detalha o bloqueio público nem a criptografia, e o repositório não traz a configuração da AWS. A situação atual é Needs Input.

## Needs Input

- **Que outras soluções foram consideradas para os anexos?** O Slack passa da causa, às 10:45, para a decisão, às 11:05, sem citar alternativas nem desvantagens. Perguntar a Rafael Lima, que deixou a empresa em 2024-06-28, ou a Thiago Fonseca, que participou da conversa.
- **Por que 10 minutos de validade?** O Slack diz só "poucos minutos", e o commit não explica o número. Perguntar a Juliana Prado, autora do código, que deixou a empresa em 2023-12-19, ou a Thiago Fonseca.
- **O bloqueio público, a criptografia e a role restrita estão ativos hoje?** Só há o plano e o aviso de que bucket e role ficaram prontos, ambos de agosto de 2021. Perguntar a Thiago Fonseca, que os criou.
- **Por que os anexos ficaram no disco local em 2019?** O commit e o documento de arquitetura só descrevem o funcionamento. Perguntar a Juliana Prado, autora do commit, ou a Helena Duarte, que estava na empresa na época.

## Evidências

**Rastros**
- `contexto/slack/arquitetura.md`: fim da migração para a AWS (2021-06-07 09:35); problema e causa (2021-08-10, 09:12 a 10:51); decisão e tarefas (2021-08-10, 11:05 a 11:12), **que sustentam a data desta ADR**; bucket e comando (2021-08-12, 10:15 e 11:40); resultado e limpeza (2021-08-18 08:50 a 2021-08-19 11:40); saída de Rafael (2024-06-28 17:00).
- `contexto/slack/geral.md`: saída de Juliana (2023-12-19 17:30).
- `docs/ARQUITETURA.md`, seção Anexos: descreve o disco local de 2019 e não foi atualizado depois da troca.

**Commits e arquivos**
- `33e9bfb`, 2019-06-07: upload e download pelo disco local, em `app/Http/Controllers/AnexoController.php` e `config/filesystems.php`.
- `72295a3`, 2021-08-10: driver do S3 em `composer.json` e S3 local em `docker-compose.yml`. O disco do S3 já constava em `config/filesystems.php`.
- `1eec607`, 2021-08-11: `app/Anexos/ArmazenamentoAnexos.php`, com gravação no S3 e link de 10 minutos.
- `220dd2e`, 2021-08-12: `app/Console/Commands/MigrarAnexosParaS3.php`, comando `anexos:migrar-para-s3`, removido em `d7a7363`.
- `6ac7756`, 2021-08-24: tipo do arquivo informado no envio.
- `e1f518b`, 2021-09-14: teste do envio ao S3, hoje em `tests/Feature/Painel/AnexoTest.php`, que também confere o redirecionamento.
- `23ac85a`, 2025-07-08: troca do S3 local em `docker-compose.yml`.
