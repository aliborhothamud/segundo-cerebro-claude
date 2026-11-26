# decisoes/

Uma decisão por arquivo: `AAAA-MM-DD-titulo.md`, com as seções **Contexto**, **Decisão**, **Consequências**
e **Alternativas**. Quem grava é o `/decide` (ou `brain.py decisao`), que também escreve a entrada no log.

- Decisão velha **não se edita**. Mudou de ideia: decisão nova com `substitui:` apontando para a velha.
- Decisão que a IA deduziu nasce com `status: proposta`; vira `ativo` quando você aceitar.
