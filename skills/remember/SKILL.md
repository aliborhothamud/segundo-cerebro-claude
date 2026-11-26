---
name: remember
description: 'Guarda algo pra sempre no segundo cérebro: preferência sobre como a pessoa quer ser atendida vai no eu.md (mostrando o diff antes), fato aprendido vai em memoria/. Use quando a pessoa disser "/remember", "lembra que", "lembra disso", "guarda isso", "anota aí", "não esquece", "de agora em diante", "daqui pra frente", "sempre que" (como regra permanente), "nunca mais". Saves something permanently: a preference goes to eu.md (showing the diff first), a learned fact goes to memoria/. Use when the user says "remember that", "keep this in mind", "from now on", "always", "never again", "note this down". Não use (do not use) para decisão com porquê (/decide), fonte de fora como link ou PDF (/ingest), tarefa a fazer, nem para consultar o que já está guardado (/ask).'
---

# /remember: guardar pra sempre

Duas caixas: **preferência** (vale em qualquer assunto e é sobre como a pessoa quer ser atendida) vai no
`eu.md`; **fato** (vale para um assunto: um número de referência, onde fica algo, uma armadilha, um
combinado) vai em `memoria/`.

## Antes de tudo: achar o cérebro
1. Leia `~/.segundo-cerebro.json` (no Windows, `%USERPROFILE%\.segundo-cerebro.json`) com a ferramenta Read.
   A chave `cerebro` é a pasta do cérebro; abaixo, `<cerebro>`.
2. O comando é `python3 "<cerebro>/_sistema/brain.py"` (no Windows, `python` no lugar de `python3`).
   Abaixo, `brain.py` quer dizer esse comando inteiro.
3. Sem o arquivo, ou se `brain.py onde` der erro: diga que o kit não está instalado (ou que o cérebro mudou
   de lugar) e que o `instalar.py` do kit resolve. Pare.

## Regras
- **Já existe?** Antes de escrever, `brain.py buscar <2 ou 3 palavras>`. Igual: diga onde está
  (`arquivo:linha`) e pare. Mudou: troque a linha antiga (no `eu.md`) ou acrescente a versão nova com a data
  (em `memoria/`).
- **Fora das caixas:** decisão com porquê → `/decide`; link, PDF, export → `/ingest`; tarefa → a lista de
  tarefas da pessoa, não o cérebro.
- **Segredo nunca**, nem senha de teste: guarde só onde ele mora ("a senha do banco está no gerenciador de
  senhas"). Saúde e dado pessoal de cliente não entram no cérebro.
- Data sempre absoluta (10/11/2026), nunca "hoje" ou "ontem".

## Preferência → eu.md (teto de 80 linhas)
1. Leia `<cerebro>/eu.md` inteiro.
2. Escreva a mudança: uma linha curta, no tom das outras, na seção certa (Quem sou, A empresa, Como quero a
   resposta, Regras que não podem falhar, Contexto). Preferência que substitui outra troca a linha antiga.
3. **Mostre o diff** num bloco `diff` e pergunte só: "Aplico?". Sem OK, não grave.
4. Com OK, aplique com a ferramenta Edit e rode `brain.py validar`. Se acusar o teto de 80 linhas, junte
   linhas parecidas ou mande o que é de um assunto só para `memoria/`, e mostre o novo diff.
5. Registre: `brain.py log --tipo nota --assunto "eu.md" --fiz "eu.md: <a preferência em uma linha>"`.

## Fato → memoria/
1. Escolha um título curto que nomeie o assunto (vira o nome do arquivo; o mesmo título acrescenta no
   arquivo que já existe).
2. Grave (JSON pelo stdin; `'JSON'` entre aspas simples protege):
   ```bash
   python3 "<cerebro>/_sistema/brain.py" memoria --entrada - <<'JSON'
   {"titulo": "Fechamento do caixa",
    "texto": "O caixa fecha no dia 25 desde 10/11/2026.\n**Por quê:** o banco credita as vendas no cartão no dia 24.\n**Como aplicar:** relatório de vendas do mês vai até o dia 25."}
   JSON
   ```
   Código 0: a saída diz se criou ou acrescentou e onde. Código 1: nada foi gravado; o stderr diz por quê.
3. Não precisa de entrada no log: guardar não é entrega.

## Commit e resposta
Se a pessoa usa git: `brain.py commit -m "memoria: <assunto>"`. Responda em até 3 linhas: o que ficou e onde
(caminho), e se foi para o `eu.md`, que passa a valer em toda conversa nova.
