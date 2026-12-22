# Registro do processo

Os arquivos de trabalho por trás da entrega que está na [branch main](https://github.com/egon89/mba-ia-desafio-arqueologia-de-decisoes/tree/main). Foram editados para publicação.

| Onde | O que é |
|---|---|
| [challenge.html](challenge.html) | Enunciado do desafio |
| [execucao/PLANO.md](execucao/PLANO.md) | Plano em etapas, papéis dos agentes e contrato de formato das ADRs |
| [execucao/CONTROLE.md](execucao/CONTROLE.md) | Estado de cada etapa, aprovações e decisões |
| [execucao/DIARIO.md](execucao/DIARIO.md) | Linha do trabalho e erros da IA |
| [execucao/CATALOGO.md](execucao/CATALOGO.md) | Decisões aprovadas antes de escrever as ADRs |
| [execucao/dossies/](execucao/dossies/) | Levantamento de evidências por recorte |
| [execucao/validacoes/](execucao/validacoes/) | Relatórios dos validadores, por etapa |
| [execucao/renderizados/](execucao/renderizados/) | Imagens dos diagramas C4, geradas dos `.puml` da main |
| [execucao/validar.py](execucao/validar.py) | Conferência automática da entrega |
| [.claude/agents/](.claude/agents/) e [.claude/commands/desafio.md](.claude/commands/desafio.md) | Os agentes e o comando que orquestrou o trabalho |

**Os dossiês são material bruto.** São anteriores às validações e podem ter erros que foram corrigidos depois. O que vale é a entrega na main.

## Rodar o validador

Com esta branch e a main em pastas separadas:

```bash
python3 execucao/validar.py --repo <pasta-da-main>
```

Para conferir também a compilação do C4, coloque o `plantuml.jar` em `execucao/ferramentas/`.
