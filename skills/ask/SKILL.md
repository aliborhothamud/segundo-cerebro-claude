---
name: ask
description: 'Responde só com o que está escrito no segundo cérebro, citando arquivo e linha; sem prova, diz "não achei". Use quando a pessoa disser "/ask", "o que o cérebro diz sobre", "onde eu anotei", "o que a gente decidiu sobre", "por que a gente fez", "quando foi que", "tem algo anotado sobre", "procura no cérebro", "me lembra o que". Answers only from what is written in the second brain, citing file and line; says "not found" when there is no proof. Use when the user asks "what does my brain say about", "where did I write", "what did we decide about", "why did we", "search my notes". Não use (do not use) para conhecimento geral, para registrar algo novo (/close, /decide, /remember) nem para buscar na internet.'
---

# /ask: responder com o que está no cérebro

A resposta sai só do que está escrito no cérebro, e cada afirmação leva `arquivo:linha`. O que não está
escrito vira "não achei". Responder pergunta não é entrega: não escreve no log.

## Antes de tudo: achar o cérebro
1. Leia `~/.segundo-cerebro.json` (no Windows, `%USERPROFILE%\.segundo-cerebro.json`) com a ferramenta Read.
   A chave `cerebro` é a pasta do cérebro; abaixo, `<cerebro>`.
2. O comando é `python3 "<cerebro>/_sistema/brain.py"` (no Windows, `python` no lugar de `python3`).
   Abaixo, `brain.py` quer dizer esse comando inteiro.
3. Sem o arquivo, ou se `brain.py onde` der erro: diga que o kit não está instalado (ou que o cérebro mudou
   de lugar) e que o `instalar.py` do kit resolve. Pare.

## Passos
1. **Mapa primeiro.** Leia `<cerebro>/MAPA.md`: uma linha por nota, com a descrição. Escolha pela descrição
   as notas que podem responder.
2. **Busque.** `brain.py buscar <termos>` devolve `arquivo:linha: trecho`, primeiro as linhas que juntam mais
   termos. Ignora acento e maiúscula; radical funciona (`preco` acha "preços"). Faça uma busca por parte da
   pergunta, com 2 a 4 palavras que estariam na mesma linha. `--json` dá a lista estruturada.
3. **Abra** cada arquivo candidato com a ferramenta Read: é o Read que confirma a linha certa.
4. **Onde olhar primeiro:**

   | Pergunta | Olhe em |
   |---|---|
   | o que aconteceu, quando | `log/AAAA-MM.md` (linhas `fiz:`, `decidi:`, `pendente:`) |
   | por que decidimos | `decisoes/` |
   | como a empresa funciona | `empresa/` (ou `areas/<empresa>/`) e a nota-porta |
   | o que o Claude aprendeu | `memoria/` |
   | o que diz uma fonte de fora | `referencias/` |
   | como a pessoa quer as coisas | `eu.md` |

## Como responder
```
<resposta direta em 1 a 3 frases, cada afirmação com a fonte em crase: `decisoes/2026-11-10-frete.md:12`>
Não achei: <o que faltou> (busquei <termos>).        ← só se faltou algo
```
- Cite só linha que você viu no Read ou no `buscar`. Número, nome e data saem como estão na fonte, sem
  arredondar.
- Fontes que divergem: mostre as duas, com a data de cada uma, e diga qual é a mais nova. Não escolha calado.
- Nada achado: "Não achei no cérebro", com os termos buscados. Não complete com conhecimento geral.
- Conhecimento geral só se ajudar, depois da resposta e marcado como "(fora do cérebro: ...)".
- Os modelos em `_sistema/modelos/` e os exemplos dos README não são fonte.
- `../Privado/` só se a pessoa pedir.
