# Validação da etapa 1 (rodada 1, 2026-12-22)

Quatro `validador-fatos`, um por dossiê. Resumo do orquestrador; a numeração é a dos validadores.
**Nenhuma decisão, data proposta ou hash caiu.** "Conferido" = o orquestrador abriu a fonte.

| Achado | Resumo | Parecer |
|---|---|---|
| A-1 | O e-mail da DPO trata a busca por CPF como já em uso; no git ela nasce em `98ff77d` | aceito, conferido |
| A-2 | Falta registrar que o PostgreSQL foi da VPS para o RDS | aceito |
| A-3 | Postmortem não é fonte "independente" da ata | aceito |
| A-4 | Riscos "discutidos", com mitigações, e não "aceitos" | aceito |
| A-5, B-3, C-1 | "Evidente" usado como "tem motivo registrado"; derrubaria VPS, AWS e PostgreSQL | aceito; definição única no PLANO |
| A-6 | `827b1b7` apagou o teste do enfileiramento | aceito, conferido |
| A-7 | Comando sem laço por clínica até 2022-11-08, não 12/07 | aceito, conferido |
| A-8, A-9 | CPF obrigatório só no servidor; segundo indício da ordem alfabética | aceito, A-8 conferido |
| B-1 | Worker em contêiner na AWS está no postmortem | aceito, conferido |
| B-2 | Sugestão de ADR Rejected para o Scout contraria o critério de aceite | aceito |
| B-4 | Jobs falhos ficam em `failed_jobs` (Postgres), não no Redis | aceito, conferido |
| B-5 a B-10 | SMS só nas 3 parceiras; relações, rastros e teleconsulta que faltavam | aceito, B-10 conferido |
| C-2 | Sessões dependem do ElastiCache; "conta criada pela migração" não tem fonte | aceito |
| C-3 | A ata de 2019 já previa rever a arquitetura se houvesse app | aceito, conferido |
| C-4 a C-12 | Imprecisões de data e atribuição, e rastros que faltavam | aceito, C-7 conferido |
| D-1 | Como nascem as clínicas desde `827b1b7` é Needs Input | aceito |
| D-2 | `lista_espera` tem escrita; o que falta é criação | aceito, conferido |
| D-3 | SMS também é o primeiro canal de quem não aceitou WhatsApp | aceito |
| D-4 | Índice em `tenant_id` nas 7 tabelas | aceito, conferido |
| D-5 | Assinar URL não chama o S3 | aceito |
| D-6 | Timeout do job encerra o worker | aceito como inferência, não executado |
| D-7 | Segunda instância subiu em 2021-08-09 e saiu em 10/08 | aceito, conferido |
| D-8 a D-14, D-16, D-17 | Datas, omissões e redação | aceito |
| D-15 | S3 no C1 e no C2 | aceito: S3 externo no C1; container de armazenamento no C2, com nota sobre o s3mock |

## Correções
Todos os achados foram aplicados pelos workers no texto dos dossiês; nenhum foi recusado. Não houve segunda rodada de validação.
Pendência levada à etapa 2: anexos em disco local passa nos 3 Es, com "estrutural" discutível.
