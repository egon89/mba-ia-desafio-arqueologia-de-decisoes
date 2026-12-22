# Controle de execução

Atualizado pelo orquestrador ao fim de cada passo. Para retomar: `/desafio`.

**Próximo passo:** nenhum. Etapa 8 aprovada; falta só o usuário enviar o link do fork.

Estados: `pendente`, `em andamento`, `em validação`, `aprovada`, `bloqueada`.

| Etapa | Entrega | Worker | Validação | Estado | Aprovada em | Commit |
|---|---|---|---|---|---|---|
| 0 | Ambiente pronto | orquestrador | `validar.py` (base) | aprovada | 2026-12-22 | sem commit |
| 1A | `dossies/A-fundacao-e-tenancy.md` | arqueologo | validador-fatos | aprovada | 2026-12-22 | sem commit |
| 1B | `dossies/B-lembretes.md` | arqueologo | validador-fatos | aprovada | 2026-12-22 | sem commit |
| 1C | `dossies/C-api-e-infra.md` | arqueologo | validador-fatos | aprovada | 2026-12-22 | sem commit |
| 1D | `dossies/D-estado-atual.md` | arqueologo | validador-fatos | aprovada | 2026-12-22 | sem commit |
| 2 | `CATALOGO.md` **(portão)** | orquestrador | usuário | aprovada | 2026-12-22 | sem commit |
| 3.1 | ADR piloto | redator-adr | validar.py + validador-fatos | aprovada | 2026-12-22 | `48863f8` |
| 3.2 | Demais ADRs | redator-adr | validar.py + validador-fatos | aprovada | 2026-12-22 | `48863f8` |
| 3.3 | Relações fechadas | orquestrador | validar.py | aprovada | 2026-12-22 | `48863f8` |
| 4 | `docs/adrs/README.md` | orquestrador | validar.py + GitHub | aprovada | 2026-12-22 | `66bb1ac` |
| 5 | `docs/HLD.md` | redator-arquitetura | validar.py + validador-fatos | aprovada | 2026-12-22 | `d6253a9` |
| 6 | `docs/c4/*.puml` | redator-arquitetura | validar.py + validador-fatos | aprovada | 2026-12-22 | `9ba699f` |
| 7 | `README.md` | orquestrador + usuário | validar.py + usuário | aprovada | 2026-12-22 | `6b8d273` |
| 8 | Validação final e push | validadores | clone novo | aprovada | 2026-12-22 | `7fcd57c` |

## Decisões tomadas

| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-22 | Controle e dossiês ficam fora do fork | O enunciado limita os caminhos que podem mudar |
| 2026-12-22 | Um commit por etapa aprovada, com autorização | Decisão do usuário |
| 2026-12-22 | Usar só os nossos agentes, não os plugins do curso | Decisão do usuário; formato e datas dos plugins conflitam com o enunciado. |
| 2026-12-22 | Adaptar aos nossos agentes o modelo MADR e as regras de C4 e Mermaid do curso | Decisão do usuário |
| 2026-12-22 | Anexos em disco local só viram ADR se couberem no teto de 16; 015 emenda 010; ADR da AWS com data de 2021-06-07 | Decisão do usuário no portão da etapa 2 |
| 2026-12-22 | Catálogo aprovado; PostgreSQL é a ADR-001 (2019-04-01); 016 emenda 007 | Decisão do usuário |

## Pendências para o usuário

- [x] Etapas 6 a 8 concluídas. Falta enviar o link do fork.
