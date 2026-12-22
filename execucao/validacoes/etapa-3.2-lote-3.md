# Validação da etapa 3.2, lote 3: ADRs 011 a 014 e 016 (2026-12-22)

Dois `validador-fatos`, cerca de 220 afirmações. Nenhum hash, caminho ou data reprovado e nenhum motivo inventado. Achados conferidos na fonte pelo orquestrador, todos aceitos.

| ADR | Achado | Gravidade | Correção |
|---|---|---|---|
| 016 | citação alterada: "já funcionava" por "já que funcionava" | erro | literal |
| 016 | e-mail saiu das opções no `16d93d2`; efeito no job; reserva também sem aceite | média, omissão | acrescentado |
| 016 | SMS dado como canal de todas as clínicas em produção; Helena "divulgou aos clientes"; BSP sem autor | baixa | corrigido |
| 014 | elogio da DPO ligado como causa ("porque") quando era ressalva ("mas") | média | corrigido |
| 014 | recusa de CPF repetido sem o escopo da clínica; CPF virou obrigatório; alcance da conversão | baixa | corrigido |
| 014 | pistas sobre a conversão e quem implementou | omissão | acrescentado |
| 011 | balanceador "só nos rastros", contra a própria ADR; título e nexos com a migração | média e baixa | corrigido |
| 012 | tipo do arquivo "ausente" sem prova; condição contada como vantagem; mudança na entrega | média e baixa | corrigido |
| 013 | trava dos lembretes no cache fora da ADR; ausência de relato contada como resultado | média e baixa | corrigido |

Observação sem mudança: a 016 reúne "WhatsApp principal" e "Cloud API em vez de BSP". O catálogo aprovou assim: o BSP é alternativa de como chegar ao mesmo canal.
