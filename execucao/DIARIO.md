# Diário do processo

Matéria-prima do README final. Registre na hora e **só o que aconteceu**: nada aqui pode ser inventado depois.

## Ferramentas

| Ferramenta | Papel |
|---|---|
| Claude Code (Opus 5.6) | leitura das fontes, plano, agentes e validador |
| Plugin `adrs-management` do curso | não executado (traduz status e Needs Input e estima datas sem fonte); o modelo MADR e as regras de C4 e Mermaid do curso foram adaptados nos nossos agentes |

## Prompts

### P1. Planejamento (2026-12-22, resumido pelo diário a partir do pedido original)
Pedido de um plano em etapas, com arquivo de controle, agente orquestrador, workers e validadores disparados após confirmação. Os prompts dos agentes estão em `.claude/agents/`.

## Erros da IA

Modelo:

### E1. Título
- **O que a IA afirmou:**
- **Evidência que denunciou:** (hash, arquivo:linha ou rastro)
- **Quem percebeu:** (usuário, validador ou script)
- **Correção:**

### E1. Motivo de custo atribuído também ao Thiago
- **O que a IA afirmou:** no plano, que "Helena e Thiago (2023-10-17) falam em custo" como motivo da unificação do banco.
- **Evidência que denunciou:** `contexto/slack/geral.md`, 2023-10-17. Quem afirma o motivo é a Helena ("a unificação do banco foi pra economizar no RDS"). O Thiago responde "sim, a conta caiu bastante depois disso", que confirma o efeito, não o motivo.
- **Quem percebeu:** agente `arqueologo` do recorte A, ao reler a fonte.
- **Correção:** a divergência passou a ser entre a ata de 2022-05-20 e a Helena.

### E2. `search_path` dado como inexistente
- **O que a IA afirmou:** no plano, que `search_path` não existe mais no sistema.
- **Evidência que denunciou:** `config/database.php` no HEAD ainda define `search_path` fixo em `public`. O que saiu em `827b1b7` foi a troca por clínica.
- **Quem percebeu:** agente `arqueologo` do recorte D.
- **Correção:** texto do plano ajustado.

### E3. Descarte por falta de motivo
- **O que a IA afirmou:** três dossiês reprovaram candidatos no E de "evidente" por não haver motivo registrado.
- **Evidência que denunciou:** a mesma régua derrubaria PostgreSQL, VPS e AWS, que também não têm motivo nas fontes. O enunciado manda usar Needs Input nesse caso.
- **Quem percebeu:** os agentes `validador-fatos` dos recortes A, B e C, de forma independente.
- **Correção:** definição única dos 3 Es no plano e descartes refeitos.

### E4. Data da mensagem tomada como data do fato
- **O que a IA afirmou:** que a segunda instância subiu e saiu em 2021-08-10.
- **Evidência que denunciou:** `contexto/slack/arquitetura.md`, 2021-08-10 09:12: "subi ontem no fim do dia". Subiu em 2021-08-09.
- **Quem percebeu:** `validador-fatos` do recorte D.
- **Correção:** data ajustada no dossiê D.

### E5. Confirmação de rastro que o código contradiz
- **O que a IA afirmou:** que a fila no Redis preservou os lembretes do incidente de 2022, repetindo o postmortem.
- **Evidência que denunciou:** o mesmo postmortem diz que os jobs falhos voltaram com `queue:retry`, e `config/queue.php` guarda jobs falhos na tabela `failed_jobs`, no PostgreSQL.
- **Quem percebeu:** `validador-fatos` do recorte B.
- **Correção:** a frase ficou atribuída ao postmortem, com a divergência registrada.

### E6. Aviso no código escrito como fato ocorrido

- **O que a IA fez:** na primeira versão da ADR-015, afirmou que "Pacientes precisaram entrar de novo no app". Na mesma ADR, citou a criptografia como condição da unificação sem dizer que faltava confirmar a conversão dos dados.
- **O que a fonte diz:** o comando de cópia (`f60eb60`) só avisa que os pacientes "vão precisar entrar de novo". A ata de 2022-05-20 registra "Falta confirmar que o comando de conversão rodou em todos os schemas sem pendência".
- **Como foi pego:** `validador-fatos`, na etapa 3.1, com conferência na fonte.
- **Correção:** o aviso é citado como aviso, e a conversão virou Needs Input.

### E7. Motivo trocado por outro parecido

- **O que a IA fez:** na ADR-004, disse que "o prazo e o tamanho do time" eram motivos da stack na ata.
- **O que a fonte diz:** a ata de 2019-04-02 cita o domínio de PHP e Laravel, o prazo e a simplicidade das telas. O tamanho do time não aparece como motivo.
- **Como foi pego:** `validador-fatos`, na etapa 3.2, por contradição com a ADR-002.
- **Correção:** "o prazo e a experiência do time".

### E8. Commit lido pela mensagem, sem notar o que ele removeu

- **O que a IA fez:** o dossiê C resumiu o `5da94bb` como "profissional e serviço na resposta", e a ADR-009 listou as mudanças dentro da v1 sem ele.
- **O que a fonte diz:** o diff também remove `profissional_id` e `servico_id` da resposta da API, já em produção. É a mudança que mais altera o contrato que o time tinha combinado não quebrar.
- **Como foi pego:** `validador-fatos`, na etapa 3.2, lendo o histórico do arquivo.
- **Correção:** a troca de campos entrou na ADR-009.

### E9. Citação que não era literal, e outra com o sentido trocado

- **O que a IA fez:** na ADR-016, pôs entre aspas "já funcionava". Na ADR-014, escreveu que a DPO elogiou a criptografia de disco "porque" protege contra roubo de disco ou backup.
- **O que a fonte diz:** Thiago escreveu "já que funcionava". A DPO escreveu "Isso é bom e deve continuar, mas protege contra outro tipo de risco": uma limitação, não a razão do elogio.
- **Como foi pego:** `validador-fatos`, na etapa 3.2, comparando por script os trechos entre aspas e relendo o e-mail.
- **Correção:** citação literal e frase reescrita.

### E10. Fluxo do lembrete sem o reenfileiramento, e "sem dados pessoais" sem prova

- **O que a IA fez:** no HLD, encerrou o fluxo do lembrete em `failed_jobs`, como se o sistema desistisse, e afirmou que o Sentry recebe erros "sem dados pessoais por padrão".
- **O que o código mostra:** a marca de enfileirado vale 1 h e `lembrete_enviado_em` só é gravado no sucesso, então o agendamento volta à fila. `send_default_pii=false` não impede que logs e mensagens de erro levem dados.
- **Como foi pego:** `validador-fatos`, na etapa 5.
- **Correção:** passo 8 do fluxo, risco de repetição e linha de observabilidade reescritos.

### E11. Sessão e limite de requisições desenhados como chamadas dos controllers

- **O que a IA fez:** no C3, ligou os controllers ao Redis com "Sessão" e "Limite", e deixou o comando de cifragem passando pelos models.
- **O que o código mostra:** sessão e limite são dos grupos de middleware (`app/Http/Kernel.php`); `CriptografarDadosPacientes` usa `DB::table`.
- **Como foi pego:** `validador-fatos`, na etapa 6.
- **Correção:** componente de middlewares e seta direta do comando ao banco.

### E12. Superlativo sem conferir

- **O que a IA fez:** no README, escreveu que a ADR-015 era "a mais ligada às demais".
- **O que os metadados mostram:** a ADR-006 tem 6 ligações e a 015 tem 3.
- **Como foi pego:** `validador-fatos`, na validação final.
- **Correção:** a frase passou a citar a divergência entre as fontes.

## Linha do trabalho

- 2026-12-22: leitura dos rastros, do histórico e do código central; criação do plano, dos agentes e do validador.
- 2026-12-22: etapa 0, conferência do ambiente (histórico completo, 163 commits; Java e PlantUML 1.2026.10 funcionando).
- 2026-12-22: etapa 1, quatro agentes `arqueologo` em paralelo (tenancy, lembretes, API e infra, estado atual). O orquestrador conferiu no git uma amostra das surpresas.
- 2026-12-22: validação da etapa 1 por quatro `validador-fatos`; correções feitas pelos mesmos workers.
- 2026-12-22: etapa 2, dossiês A, B e C consolidados em um catálogo com 16 decisões, relações, Needs Input, divergências e descartados.
- 2026-12-22: etapa 3.1, ADR-015 escrita como piloto. O contrato de formato ganhou regras de preenchimento antes das outras 15.
- 2026-12-22: etapa 3.1, ADR-015 validada (cerca de 75 afirmações, 11 achados aceitos e corrigidos).
- 2026-12-22: etapa 3.2, lote 1 escrito (ADRs 001 a 005), um redator por ADR.
- 2026-12-22: etapa 3.2, lote 1 validado (cerca de 170 afirmações, 1 erro e imprecisões, todos corrigidos).
- 2026-12-22: etapa 3.2, lote 1 aprovado e lote 2 escrito (ADRs 006 a 010).
- 2026-12-22: etapa 3.2, lote 2 validado (cerca de 210 afirmações, nenhum erro factual, duas omissões relevantes corrigidas).
- 2026-12-22: etapa 3.2, lote 2 aprovado e lote 3 escrito (ADRs 011 a 014 e 016). Conjunto de 16 completo.
- 2026-12-22: etapa 3.2, lote 3 validado (cerca de 220 afirmações, 1 erro de citação e imprecisões, corrigidos).
- 2026-12-22: etapa 3 aprovada; relações fechadas e 16 ADRs commitadas (`48863f8`, sem push).
- 2026-12-22: etapa 4, índice gerado a partir dos metadados das ADRs; 22 relações e 17 descartados.
- 2026-12-22: índice aprovado e commitado (`66bb1ac`, sem push); HLD despachado.
- 2026-12-22: etapa 5, HLD escrito pelo redator-arquitetura, validado (cerca de 170 afirmações) e corrigido.
- 2026-12-22: HLD aprovado e commitado (`d6253a9`, sem push); C4 despachado.
- 2026-12-22: etapa 6, C4 escrito, validado e corrigido.
- 2026-12-22: C4 aprovado e commitado (`9ba699f`, sem push); README iniciado.
- 2026-12-22: README aprovado e commitado (`6b8d273`, sem push); etapa 8 iniciada.
- 2026-12-22: etapa 8, validação final e clone local; duas correções aplicadas.
- 2026-12-22: ajustes finais commitados e enviados (`7fcd57c`); clone do GitHub com 0 erros.
- 2026-12-22: Mermaid conferido no GitHub pelo usuário; etapa 8 aprovada. Desafio concluído.
- 2026-12-22: registro do processo preparado para publicação na branch `processo` do fork.
