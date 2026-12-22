# ADR-014: Criptografia de CPF e notas clínicas por campo, com hash para busca

- **Status:** Accepted
- **Data:** 2022-05-04
- **Decisores:** Rafael Lima (aceitou a orientação e comunicou o time); Paula Mendes, DPO de consultoria externa (propôs a criptografia, o hash e a ordem). Helena Duarte acompanhou a consulta, sem posição registrada. Rafael e Juliana Prado implementaram
- **Relações:** nenhuma

## Contexto e problema

Em maio de 2022, os dados de cada clínica ficavam em um schema próprio do PostgreSQL ([ADR-003](ADR-003-um-schema-por-clinica.md)). O time avaliava guardar os dados de todas as clínicas juntos e consultou a DPO, a encarregada de proteção de dados.

Paula Mendes respondeu em 2022-05-03. Do ponto de vista da LGPD, unificar "não é proibido, mas muda o nível de proteção que hoje vem "de graça" pela separação". Em uma base única, "uma consulta mal escrita que traga registros de outra clínica" mostraria os dados em texto claro.

No repositório da época, a coluna `cpf` era um texto de até 14 caracteres e `notas_clinicas` era texto comum, as duas sem criptografia na aplicação. Era preciso decidir como proteger esses dados antes de mexer na estrutura do banco.

## Fatores de decisão

Todos vêm do e-mail da DPO, de 2022-05-03:

- **Quem olha a tabela não pode ler os dados.** Só a aplicação, com a chave, deve conseguir. As notas são "dado de saúde, portanto sensível".
- **A recepção precisa achar o paciente pelo CPF.** Ela "busca paciente por CPF o tempo todo", e o CPF criptografado "não pode ser pesquisado diretamente".
- **A proteção precisa existir antes da unificação**, já com os dados antigos convertidos.

## Opções consideradas

As três aparecem no e-mail de 2022-05-03, escrito pela DPO. Nenhuma fonte registra comparação de algoritmos ou bibliotecas.

- **Contar só com a criptografia em repouso** do banco na AWS, que já estava ativa.
- **Criptografar por campo junto com a unificação ou depois dela.**
- **Criptografar por campo antes da unificação, com um hash do CPF para a busca.** **Escolhida.**

## Decisão

Gravar o CPF e as notas clínicas já criptografados pela aplicação e guardar, ao lado do CPF, um hash com chave secreta para a busca. Rafael aceitou em 2022-05-04: "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu".

O que ficou combinado:

- o hash "sempre dá o mesmo resultado para o mesmo CPF mas não permite voltar ao número", e a busca compara esse valor;
- a chave do hash fica "separada do banco, como a chave de criptografia";
- os dados existentes são convertidos antes da unificação.

A forma técnica aparece na ata de 2022-05-20: cast `encrypted` do Laravel em `cpf` e `notas_clinicas`, e coluna `cpf_hash` com HMAC-SHA256 e chave própria. O código confirma os dois (`1be1d22` e `98ff77d`).

## Prós e contras das opções

Tudo nesta seção vem do e-mail de 2022-05-03.

**Só a criptografia em repouso**
- A favor: "Isso é bom e deve continuar". Protege contra "alguém levar o disco ou um backup", que a DPO chama de "outro tipo de risco".
- Contra: "não basta". "Não protege contra acesso pela aplicação nem contra consultas".

**Criptografar junto com a unificação ou depois**
- A favor: Needs Input.
- Contra: "Não recomendo fazer as duas coisas ao mesmo tempo nem "criptografar depois"". O e-mail não detalha o motivo.

**Criptografar antes, com hash do CPF**
- A favor: quem olha a tabela "vê apenas um texto embaralhado".
- A favor: o hash permite buscar pelo CPF sem guardar o número legível.
- Contra: o CPF criptografado deixa de ser pesquisável, o que exige guardar e consultar um segundo valor, com chave secreta.

## Divergência entre fontes

### A busca por CPF e as notas já existiam?

- **E-mail, 2022-05-03:** a busca por CPF "precisa continuar funcionando". A ata também conta `notas_clinicas` entre os dados existentes a converter.
- **Repositório:** até `1be1d22`, a lista de pacientes só buscava por nome. A busca por CPF nasce em `98ff77d`, em 2022-05-12. A coluna de notas existia desde 2019-04-18 (`fb963ec`), mas o campo na tela, a gravação e a exibição na ficha só surgem em `1be1d22`, junto com a criptografia.

**Adotado: o repositório**, para o que o sistema oferecia. Ele não mostra como a recepção trabalhava nem o que havia no banco de produção (Needs Input).

### Quando entrou em produção

A ata diz que os casts e o `cpf_hash` "já estão em produção desde 17/05". O git mostra os commits em 2022-05-10 e 2022-05-12, e o comando de conversão em 2022-05-17, às 16h (`1896d92`). **Adotada: a ata**, única fonte sobre o deploy. O git não o comprova nem o contradiz.

## Consequências

### Positivas

- **Condição para unificar os dados.** Em 2022-05-20, a ata definiu que a unificação só começaria com esta criptografia em produção e os dados existentes convertidos ([ADR-015](ADR-015-schema-unico-com-tenant-id.md)).
- **CPF repetido passou a ser recusado.** Desde 2022-06-28 (`827b1b7`), o cadastro usa o `cpf_hash` para verificar se já há um paciente com o mesmo CPF na clínica. No mesmo commit, o CPF passou a ser obrigatório no cadastro.

### Negativas

- **Os dados antigos precisaram de conversão.** O `1be1d22` mudou o tipo da coluna `cpf`, e o `1896d92` criou o comando que percorre os schemas. Em 2022-05-20, faltava confirmar que ele rodara em todos, "sem pendência" (Needs Input).
- **A busca depende do hash gravado.** Ela só encontra o CPF completo e só em registros com `cpf_hash`, preenchido ao salvar um CPF novo ou alterado ou pelo comando de conversão, que só trata CPF ainda em texto claro (`98ff77d`, `1896d92`).
- **Há uma segunda chave para administrar.** A `CPF_HASH_KEY` entrou na configuração ao lado da `APP_KEY` (`98ff77d`). Um teste de 2022-05-24 mostra que trocar essa chave muda o hash do mesmo CPF (`0b019de`).

## Needs Input

- **A conversão terminou em todos os schemas antes da cópia dos dados?** A ata pedia a confirmação até 2022-05-27, e nenhuma fonte a registra. O comando de cópia (`f60eb60`) não verificava se os dados estavam criptografados, e o de conversão continua no repositório, enquanto os outros comandos de migração foram removidos em 2022-08-09 (`d7a7363`). Perguntar a Thiago Fonseca, responsável pela janela de migração, ou a Juliana Prado, responsável pelo item, que deixou a empresa em 2023-12-19.
- **Onde ficam as chaves em produção, e há rotação?** O código lê as duas de variáveis de ambiente, e nenhuma fonte descreve a produção. Perguntar a Thiago Fonseca.
- **O relatório de impacto (RIPD) foi atualizado?** Rafael ficou de avisar a DPO quando houvesse data. Perguntar a Paula Mendes ou a Helena Duarte, que recebeu o e-mail.
- **O acesso direto ao banco de produção foi restringido e registrado?** A DPO recomendou, e a resposta de Rafael e a ata não tratam disso. Perguntar a Thiago Fonseca.
- **Por que só esses dois campos?** O e-mail justifica as notas como dado de saúde, mas não explica a escolha do CPF nem cita os demais dados do paciente. Perguntar a Paula Mendes.
- **Como a recepção buscava por CPF e onde as notas eram registradas antes de maio de 2022?** O repositório não tinha nenhuma das duas funções. Perguntar a Helena Duarte ou a Marcos Teixeira.
- **Que vantagem haveria em criptografar junto ou depois?** O e-mail só rejeita a ideia. Perguntar a Paula Mendes ou a Rafael Lima, que deixou a empresa em 2024-06-28.

## Evidências

**Rastros**
- `contexto/emails/2022-05-03-dpo-criptografia.md`: orientação da DPO (2022-05-03 17:42) e aceite de Rafael (2022-05-04 09:15), **que sustenta a data desta ADR**.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`: forma técnica, situação em produção e conversão pendente.
- `contexto/slack/geral.md`: saída de Juliana (2023-12-19 17:30).
- `contexto/slack/arquitetura.md`: saída de Rafael (2024-06-28 17:00).

**Commits e arquivos**
- `fb963ec`, 2019-04-18: coluna `notas_clinicas` na tabela de agendamentos.
- `1be1d22`, 2022-05-10: casts em `app/Models/Paciente.php` e `app/Models/Agendamento.php`; notas na tela e na gravação; `database/migrations/tenant/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php`.
- `98ff77d`, 2022-05-12: `app/Criptografia/HashCpf.php`, coluna `cpf_hash`, chave em `config/app.php` e busca em `app/Http/Controllers/PacienteController.php`.
- `1896d92`, 2022-05-17: `app/Console/Commands/CriptografarDadosPacientes.php`.
- `0b019de`, 2022-05-24: `tests/Feature/CriptografiaTest.php` e `tests/Unit/HashCpfTest.php`.
- `827b1b7`, 2022-06-28: verificação de CPF repetido no cadastro; o comando de conversão deixa de percorrer schemas.
