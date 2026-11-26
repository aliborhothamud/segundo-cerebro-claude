# log/

Um arquivo por mês (`2026-11.md`), só acréscimo: entrada nova vai no fim, entrada antiga nunca muda.
O `brain.py validar` compara com o último commit e acusa linha antiga alterada ou apagada.

Formato de cada entrada (tipo: entrega, decisao, ingestao, revisao ou nota):

    ## [2026-11-10 21:30] primeira estrutura · entrega
    - fiz: importei o histórico do chat e escrevi o eu.md
    - decidi: o cérebro mora numa pasta só, com git
    - pendente: ligar o repositório privado no GitHub
    - fonte: ../Dados/exports/

Quem escreve é o `/close` (ou `brain.py log`).
