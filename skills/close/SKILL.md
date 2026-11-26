---
name: close
description: 'Fecha uma entrega no segundo cérebro: grava no log do mês o que foi feito, o que foi decidido e o que ficou pendente. Use quando a pessoa disser "/close", "fecha a entrega", "fecha isso", "registra no log", "terminei, registra", "anota o que fizemos", "encerra a tarefa". Closes a deliverable in the second brain: appends a log entry with what was done, decided and left pending. Use when the user says "close this out", "wrap this up", "log what we did", "we are done, record it". Não use (do not use) em ajuste pequeno, resposta a pergunta, fim de conversa sem entrega ou passo intermediário; decisão com porquê é /decide, fato que vale pra sempre é /remember.'
---

# /close: fechar uma entrega

Uma entrega terminada vira **uma entrada `entrega`** no `log/AAAA-MM.md` do cérebro, com o que foi feito,
decidido e o que ficou pendente. Quem grava é o `brain.py`, que valida antes de escrever. Nunca escreva no
log à mão.

## Antes de tudo: achar o cérebro
1. Leia `~/.segundo-cerebro.json` (no Windows, `%USERPROFILE%\.segundo-cerebro.json`) com a ferramenta Read.
   A chave `cerebro` é a pasta do cérebro; abaixo, `<cerebro>`.
2. O comando é `python3 "<cerebro>/_sistema/brain.py"` (no Windows, `python` no lugar de `python3`).
   Abaixo, `brain.py` quer dizer esse comando inteiro.
3. Sem o arquivo, ou se `brain.py onde` der erro: diga que o kit não está instalado (ou que o cérebro mudou
   de lugar) e que o `instalar.py` do kit resolve. Pare.

## Quando não usar
Ajuste pequeno, resposta a pergunta, passo no meio de um trabalho maior: não é entrega. Se a mesma entrega
já tem entrada desta conversa no log, não grave outra.

## Passos
1. **Monte a entrada a partir da conversa**, uma linha por item, sem quebra de linha:
   - `fiz` (1 a 3): o que ficou pronto, com a prova (o arquivo criado, o número conferido).
   - `decidi`: só decisão que já tem arquivo em `decisoes/`, com o link `[[AAAA-MM-DD-titulo]]`.
   - `pendente`: o que falta e de quem depende.
   - `fonte`: de onde veio, se veio de fora (`../Dados/...` ou URL).
   - `assunto`: 2 a 4 palavras sobre o que é a entrega.
   Só entra o que aconteceu nesta conversa. Número que ninguém mediu não entra. Segredo nunca.
2. **Grave**. Para texto com aspas ou crase, use o JSON pelo stdin (as aspas simples em `'JSON'` protegem):
   ```bash
   python3 "<cerebro>/_sistema/brain.py" log --entrada - <<'JSON'
   {"assunto": "tabela de preços", "tipo": "entrega",
    "fiz": ["revisei a tabela de preços de 2027 em empresa/produtos/tabela-2027.md"],
    "pendente": ["confirmar o frete com a transportadora (dono: eu)"]}
   JSON
   ```
   Para algo curto: `brain.py log --assunto "..." --fiz "..." --pendente "..."` (repita a opção para mais
   de um item). `--simular` mostra a entrada sem gravar.
3. **Leia o resultado.** Código 0: gravado (a saída mostra a entrada). Código 1: nada foi gravado; o motivo
   está no stderr (link que não resolve, segredo, linha vazia). Corrija e rode de novo. Linha que começa com
   `aviso: já existente no log` é problema antigo, não desta entrada: mostre à pessoa, não edite o log.
4. **Decisão sem registro.** Se a conversa teve decisão com porquê que não está em `decisoes/`, ofereça
   o `/decide` para cada uma, uma por vez.
5. **Commit (se a pessoa usa git):** `brain.py commit -m "log: <assunto>"`. Ele só adiciona as pastas do
   cérebro e recusa se o `validar` acusar erro. Push só se a pessoa pedir (`--push`).

## Resposta (até 4 linhas)
```
Fechado: <assunto>
- Log: log/AAAA-MM.md (commit <hash> ou "sem commit")
- Pendente: <o que ficou, ou "nada">
- Decisões: <n registradas, ou "ofereço /decide para: ...">
```
