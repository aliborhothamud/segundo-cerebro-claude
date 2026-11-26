---
name: review-brain
description: 'Faz a faxina do segundo cérebro: roda o validador, aponta notas órfãs, links quebrados, propostas e projetos parados, e devolve propostas numeradas sem editar nada sem OK. Use quando a pessoa disser "/review-brain", "revisa o cérebro", "faxina no cérebro", "o cérebro tá consistente?", "tem link quebrado?", "tem nota parada?", "o que tá desatualizado?", "revisão da semana". Reviews and tidies the second brain: runs the validator, flags orphan notes, broken links, stale proposals and idle projects, and returns numbered proposals without editing anything until approved. Use when the user says "review my brain", "clean up my notes", "check for broken links", "what is out of date". Não use (do not use) para responder uma pergunta sobre o conteúdo (/ask) nem para registrar algo novo (/close, /decide, /remember).'
---

# /review-brain: faxina do cérebro

Lê, confere e **propõe**. Nota da pessoa, `eu.md`, decisão e entrada antiga do log não mudam sem o OK dela.
Pergunta pontual ("tem link quebrado?"): rode só o passo 2 e responda, sem entrada no log.

## Antes de tudo: achar o cérebro
1. Leia `~/.segundo-cerebro.json` (no Windows, `%USERPROFILE%\.segundo-cerebro.json`) com a ferramenta Read.
   A chave `cerebro` é a pasta do cérebro; abaixo, `<cerebro>`.
2. O comando é `python3 "<cerebro>/_sistema/brain.py"` (no Windows, `python` no lugar de `python3`).
   Abaixo, `brain.py` quer dizer esse comando inteiro.
3. Sem o arquivo, ou se `brain.py onde` der erro: diga que o kit não está instalado (ou que o cérebro mudou
   de lugar) e que o `instalar.py` do kit resolve. Pare.

## Passos
1. **Mapa em dia:** `brain.py mapa` (só regenera o índice; não toca em nota).
2. **Validador:** `brain.py --json validar`. Código 1 com a lista = há erro (é achado, não falha da skill).
   Código 1 sem lista, com traceback = o validador quebrou: pare e mostre o erro à pessoa.
   Cada problema tem `nivel`, `codigo`, `arquivo`, `linha` e `mensagem`. Os códigos:
   - erros: `frontmatter`, `wikilink`, `log`, `so-acrescimo`, `decisao`, `decisao-editada`, `referencia`,
     `segredo`, `tamanho`, `estrutura`;
   - avisos: `orfa`, `proposta-velha`, `projeto-sem-proxima`, `projeto-parado`, `nome-repetido`, `mapa`.
3. **Leia os dois lados** de cada achado com a ferramenta Read e confirme com `arquivo:linha`. Achado que
   não se confirma sai.
4. **Monte as propostas numeradas**, nesta ordem: segredo (urgente: o valor precisa sair e, se já foi para o
   git, a chave precisa ser trocada na origem), erros do log, outros erros, projetos parados, propostas
   velhas, órfãs. Agrupe avisos iguais numa linha ("6 notas órfãs em empresa/clientes/").
   - Link quebrado: diga qual nota provavelmente era o alvo (`brain.py buscar <nome>`).
   - Órfã: sugira em qual nota-porta ela entra.
   - Proposta velha: pergunte "aceita ou veta?".
   - Projeto sem próxima ação ou parado: pergunte qual é o próximo passo, ou se ele deve ser arquivado.
   - Linha antiga do log alterada: a proposta é desfazer (`git checkout HEAD -- log/AAAA-MM.md`) e
     acrescentar a correção no fim.
5. **Registre a revisão** (com a pessoa vendo):
   ```bash
   python3 "<cerebro>/_sistema/brain.py" log --entrada - <<'JSON'
   {"assunto": "revisao do cerebro", "tipo": "revisao",
    "fiz": ["validar: 0 erro(s), 7 aviso(s); 3 propostas abaixo"],
    "pendente": ["aceitar ou vetar as propostas 1 a 3 da revisão"]}
   JSON
   ```

## Resposta
A linha `Resumo:` do validador, as propostas numeradas com a prova (`arquivo:linha`) e uma pergunta só:
"quais você aceita? (ex.: 'aceito 1 e 3')".

## Depois do OK (só os números aprovados)
Mostre o diff de cada nota antes de salvar, aplique com a ferramenta Edit, rode `brain.py validar` (zero
erro) e `brain.py commit -m "revisao: aplica propostas <n>"`. Decisão nova ou aceite de proposta passa pelo
`/decide`. Entrada antiga do log nunca se edita.
