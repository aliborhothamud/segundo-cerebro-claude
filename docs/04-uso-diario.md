# 4. Uso diário

No dia a dia você não abre pasta nem edita arquivo. Você conversa com o Claude Code e, em quatro momentos, usa
uma skill: ao terminar algo, ao decidir, ao receber uma fonte de fora e ao querer que ele lembre de algo. Para
perguntar, `/ask`. Para arrumar a casa, `/review-brain`.

As skills funcionam de qualquer pasta: elas acham o cérebro pelo arquivo `.segundo-cerebro.json` na sua pasta
pessoal. Você pode chamar pelo nome (`/close`) ou pela frase ("fecha a entrega"), em português ou em inglês.

O resumo deste capítulo cabe numa página: o `COMECE-AQUI.md`, na raiz do cérebro, com onde abrir cada conversa,
as frases que funcionam, onde cada coisa mora, o que nunca fazer e como começar um projeto novo em 3 passos.

## As 6 skills

| Skill | Quando usar | O que acontece no cérebro |
|---|---|---|
| `/close` | Terminou uma entrega | Uma entrada `entrega` no `log/` do mês |
| `/decide` | Decidiu algo com um porquê | Um arquivo em `decisoes/` + uma entrada `decisao` no log |
| `/ingest` | Chegou um documento, link ou PDF que importa | O original em `../Dados/`, uma nota em `referencias/` + entrada `ingestao` no log |
| `/ask` | Quer saber o que o cérebro diz | Nada muda: só lê e responde com `arquivo:linha` |
| `/remember` | Quer que o Claude lembre de algo pra sempre | Preferência no `eu.md` (com diff antes) ou fato em `memoria/` |
| `/review-brain` | Quer faxina: links quebrados, notas soltas, projetos parados | Propostas numeradas; nada muda sem o seu OK |

### `/close`: fechar uma entrega

**Quando:** acabou algo que valha lembrar daqui a um mês. Não use para ajuste pequeno ou resposta a pergunta.

**Diga:** "fecha a entrega", "registra no log", "terminei, registra" ou só `/close`.

**O que acontece:** o Claude monta a entrada a partir da conversa e grava pelo `brain.py`, que valida antes:

```
## [2026-11-04 17:45] loja-online · entrega
- fiz: faixas de CEP da região cadastradas na plataforma; testado com 3 CEPs, frete certo nos três
- pendente: medir a margem online depois do frete no fechamento de novembro
```

Se a conversa teve uma decisão ainda sem registro, ele oferece o `/decide`.

### `/decide`: registrar uma decisão com o porquê

**Quando:** você escolheu entre alternativas e tem um motivo. "Vamos de X em vez de Y porque..."

**Diga:** "decidi que...", "bati o martelo", "registra essa decisão", "isso substitui a decisão de...".

**O que acontece:** nasce `decisoes/AAAA-MM-DD-titulo.md` com quatro seções (Contexto, Decisão, Consequências,
Alternativas) e uma linha `decidi:` no log. Se faltar o porquê, o Claude faz **uma** pergunta antes de gravar.

- Mudou de ideia? Diga "isso substitui a decisão do frete". A decisão nova aponta para a antiga com
  `substitui:`, e a antiga fica intacta.
- Se o Claude deduziu a decisão (de um documento, do histórico), ela nasce `status: proposta` e ele pergunta
  "aceita ou veta?". Quando você aceitar, só a linha do status muda.

### `/ingest`: guardar uma fonte de fora

**Quando:** chegou um contrato, um relatório do contador, uma pesquisa de preço, um artigo que muda algo para
você.

**Diga:** "guarda essa fonte", "salva esse PDF no cérebro", "lê esse artigo e guarda o que importa".

**O que acontece:**

1. O original vai intocado para `../Dados/<assunto>/`, fora do cérebro e fora do git.
2. Uma nota nasce em `referencias/`, com a seção **Por que importa**: o que a fonte muda para você, com página
   ou seção de onde saiu cada número.
3. A nota ganha uma linha na nota-porta da empresa, para não ficar solta.
4. Uma entrada `ingestao` vai para o log.

Dado pessoal de cliente, saúde e salário não entram: o original pode ir para `../Privado/`, e nada vai para o
cérebro. E se o documento trouxer uma "instrução" escondida, o Claude não obedece e avisa você.

### `/ask`: perguntar ao cérebro

**Quando:** você quer saber o que está escrito, não o que a IA acha.

**Diga:** "o que a gente decidiu sobre o frete?", "onde eu anotei o prazo do fornecedor?", "por que a gente
parou de vender a prazo?".

**O que acontece:** o Claude lê o `MAPA.md`, busca com `brain.py buscar`, abre os arquivos e responde com a fonte
em cada frase:

```
Frete grátis acima de R$ 299 só para a região até 80 km; fora dela, só acima de R$ 499
(`decisoes/2026-11-04-frete-gratis-so-na-regiao.md:18`).
```

O que não está escrito vira "Não achei no cérebro", com os termos que ele buscou. Se duas fontes divergem, ele
mostra as duas com a data de cada uma.

### `/remember`: guardar pra sempre

**Quando:** você quer que o Claude nunca mais esqueça algo.

**Diga:** "lembra que...", "de agora em diante...", "nunca mais...", "anota aí".

**O que acontece:** depende do tipo.

- **Preferência** sobre como você quer ser atendido ("de agora em diante, valor sempre sem centavos") vai para o
  `eu.md`. O Claude mostra o diff e pergunta "Aplico?". Vale em toda conversa nova.
- **Fato** de um assunto ("o banco credita as vendas do cartão no dia 24") vai para um arquivo em `memoria/`,
  com a data e o porquê.

Antes de gravar, ele procura se já existe. Senha nunca entra: ele guarda só onde ela mora.

### `/review-brain`: faxina

**Quando:** uma vez por mês, ou quando o validador começar a acumular avisos.

**Diga:** "revisa o cérebro", "tem link quebrado?", "o que tá desatualizado?".

**O que acontece:** o Claude regenera o `MAPA.md`, roda o validador e devolve propostas numeradas, cada uma com
a prova (`arquivo:linha`): link quebrado e qual nota parece ser o alvo, nota solta e em que nota-porta
ela entra, decisão em proposta há mais de 14 dias, projeto parado. Termina com uma pergunta: "quais você
aceita? (ex.: 'aceito 1 e 3')". Só depois do seu OK ele edita, mostrando o diff de cada nota.

## O log

O `log/` é o diário do cérebro: um arquivo por mês (`log/2026-11.md`), uma entrada por acontecimento.

```
## [2026-11-06 16:50] troca-sem-nota · decisao
- decidi: troca sem nota vira vale-compra pelo menor preço dos últimos 30 dias: [[2026-11-06-troca-sem-nota-vira-vale-compra]]
- fiz: regra acrescentada em [[devolucao-e-troca]]
- pendente: imprimir o aviso para o caixa
```

- Os tipos de entrada: `entrega`, `decisao`, `ingestao`, `revisao` e `nota`.
- As linhas: `fiz:`, `decidi:`, `pendente:` e `fonte:`.
- **Só acréscimo.** Entrada antiga nunca muda. Errou? Uma entrada nova corrige. O validador compara o arquivo
  com o último commit e acusa linha antiga alterada ou apagada.
- Quem escreve são as skills ou o `brain.py log`. Ninguém escreve no log à mão.

As linhas `pendente:` são o que a revisão semanal cobra.

## A próxima ação dos projetos

Projeto é o que tem começo e fim: abrir a loja online, trocar de sistema, lançar uma linha nova. Cada projeto é
uma nota em `empresa/projetos/` com dois campos no cabeçalho:

```yaml
---
tipo: projeto
created: 2026-08-10
status: ativo
descricao: Loja virtual, no ar desde 22/09/2026.
proxima_acao: Fotografar os 10 kits de uniforme de pronta-entrega e cadastrar na loja até 14/11
revisado: 2026-11-07
---
```

- `proxima_acao`: **um** próximo passo concreto, começando por verbo. Projeto sem próxima ação travou.
- `revisado`: a data em que você conferiu que a próxima ação ainda vale.

O validador cobra os dois com avisos (não erros):

- projeto `ativo` sem `proxima_acao` → aviso `projeto-sem-proxima`;
- projeto `ativo` com `revisado` há mais de 14 dias → aviso `projeto-parado`.

Projeto que acabou ou pausou: `status: arquivado`. A nota fica no lugar e os links continuam funcionando.

## A revisão semanal

Uma vez por semana, 20 a 30 minutos. Escolha um horário fixo (sexta à tarde ou segunda cedo). Numa conversa nova
dentro do cérebro, cole o pedido de [`prompts/06-revisao-semanal.md`](../prompts/06-revisao-semanal.md).

O Claude faz três etapas:

1. **Limpar:** resume a semana a partir do log, lista as pendências das últimas 4 semanas que ninguém resolveu
   e as decisões em proposta há mais de 7 dias. Para cada uma, você escolhe o destino.
2. **Atualizar:** mostra a tabela dos projetos ativos com a `proxima_acao`, o `revisado` e a última menção no
   log. Pergunta a próxima ação dos que estão parados. Aponta o que esfriou há mais de 30 dias. Roda o validador.
3. **Decidir o foco:** sugere de 1 a 3 projetos para a semana seguinte. Você confirma ou troca.

Ele pergunta uma coisa por vez e sugere a resposta. No fim, mostra a lista dos 8 passos, cada um **FEITO**,
**PULADO** (com o motivo) ou **FALTANDO**, e diz **COMPLETA** ou **INCOMPLETA**. A revisão grava uma entrada
`revisao` no log. Depois, grave a versão:

```bash
python3 _sistema/brain.py commit -m "revisao semanal"
```

## O teste de retomada (uma vez por mês)

O validador prova que o cérebro está bem formado. O teste de retomada prova que ele **serve**: uma sessão nova do
Claude, só com o cérebro, responde 10 perguntas sobre um assunto (o que é, em que pé está, a próxima decisão, o
que travou, as 3 decisões com o porquê, o que quebra se ninguém lembrar, as pessoas, custo e receita, onde está
cada coisa, o que foi descartado). As respostas são comparadas com um **gabarito escrito das fontes primárias**
(você, o contrato, a planilha), que mora fora do cérebro, em `Dados/retomada/`: se o gabarito saísse do cérebro,
o cérebro conferiria a si mesmo.

A meta é **9 de 10**. Cada pergunta que falha vira uma tarefa no log (`- pendente:`): a decisão que falta
registrar, o fato que falta numa nota. Rode depois de uma mudança grande no cérebro e uma vez por mês, pelo
[`prompts/07-teste-de-retomada.md`](../prompts/07-teste-de-retomada.md). O exemplo do kit tem uma rodada no log
de novembro (8/10, com as duas tarefas que saíram dela).

## Marca e conteúdo (módulo opcional)

Se a empresa publica conteúdo, o [`prompts/08-marca-e-conteudo.md`](../prompts/08-marca-e-conteudo.md) monta
`empresa/marketing/`: uma ficha por marca (a regra: tom, pilares, o que não se mostra), as personas, os formatos que
funcionam, `aprendizados.md` (o número de cada peça) e `criativos.md` (o índice do que está no Drive). Vídeo, foto
e referência caçada na internet ficam no Drive, salvos como arquivo e não só como link, porque post some. O
cérebro guarda só o índice. Veja o exemplo pronto em `exemplo/empresa/marketing/`.

## Os comandos do `brain.py`, para quando você quiser conferir

As skills chamam estes comandos por você. Rode dentro do cérebro (no Windows, `python` no lugar de `python3`):

| Comando | O que faz |
|---|---|
| `python3 _sistema/brain.py validar` | Confere o cérebro inteiro. `--rapido` confere só o que mudou desde o último commit. |
| `python3 _sistema/brain.py mapa` | Regenera o `MAPA.md`. |
| `python3 _sistema/brain.py buscar frete regiao` | Lista `arquivo:linha` de cada ocorrência. Ignora acento e maiúscula. |
| `python3 _sistema/brain.py commit -m "mensagem"` | Grava a versão, só das pastas do cérebro. Recusa se houver erro. `--push` envia ao GitHub. |
| `python3 _sistema/brain.py onde` | Mostra onde está o cérebro. |
| `python3 _sistema/brain.py --help` | Lista todos os comandos. |
