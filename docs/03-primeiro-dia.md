# 3. O primeiro dia

**A meta:** em menos de uma hora, abrir uma conversa nova no Claude Code, perguntar algo da sua empresa e
receber a resposta certa com a fonte (`arquivo:linha`). Sem colar contexto nenhum.

Os passos 0 a 4 levam você até essa resposta pelo caminho mais curto. O passo 5 traz o histórico inteiro dos
seus chats.

| Passo | Tempo | Obrigatório? |
|---|---|---|
| 0. Ver o exemplo funcionando | 5 min | não, mas ajuda |
| 1. Pedir o export do histórico | 10 min (e esperar o e-mail) | sim |
| 2. Escrever o `eu.md` | 15 min | sim |
| 3. A primeira nota da empresa | 15 min | sim |
| 4. A prova | 5 min | sim |
| 5. Trazer o histórico (prompt 02) | 30 min a 2 h | quando o export chegar |
| 6. Google Drive e ERP | 15 a 60 min cada | opcional |

## Antes de começar: o cérebro vazio é assim mesmo

Logo depois da instalação, o cérebro tem a estrutura e quase nenhum conteúdo:

- o `MAPA.md` lista só duas notas: `[[eu]]` e `[[empresa]]`;
- as pastas `clientes/`, `produtos/`, `processos/` e `projetos/` têm só um `README.md` explicando o que vai nelas;
- o `eu.md` tem perguntas no lugar das respostas;
- `log/`, `decisoes/`, `referencias/` e `memoria/` têm só o `README.md`;
- o validador diz `0 erro(s), 0 aviso(s) em 22 arquivo(s) .md`;
- na raiz, o `COMECE-AQUI.md` é o guia de bolso: onde abrir cada conversa, as frases que funcionam e o que nunca
  fazer. Leia antes de tudo; são 2 minutos.

Nada disso é erro: o conteúdo chega nos próximos passos.

## Passo 0 · Ver o exemplo funcionando (5 min)

A pasta `exemplo/` do kit é o cérebro de uma loja de esportes fictícia, já preenchido. No terminal, dentro da
pasta do kit:

```bash
cd exemplo
claude
```

Pergunte:

```
Por que o frete grátis da loja online só vale para a região? Cite a fonte.
```

A resposta vem da decisão `decisoes/2026-11-04-frete-gratis-so-na-regiao.md`: o frete para longe derrubava a
margem do pedido para 14%. O seu cérebro vai responder assim sobre a sua empresa. Saia com `/exit`.

## Passo 1 · Pedir o export do histórico (10 min)

O seu histórico de conversas com o ChatGPT e o Claude é a matéria-prima do cérebro. O link de download chega
por e-mail, e pode demorar de minutos a alguns dias. Peça agora e siga para o passo 2 enquanto espera.

Siga o [`prompts/01-exportar-historico.md`](../prompts/01-exportar-historico.md): ele mostra o caminho dos menus
no ChatGPT e no claude.ai, como copiar a Memória do ChatGPT (que não vem no export) e onde guardar os arquivos
(`Dados/exports/`, fora do cérebro).

## Passo 2 · Escrever o `eu.md` (15 min)

O `eu.md` diz ao Claude quem você é e como você quer a resposta. Ele entra em toda conversa.

Abra o Claude Code dentro do cérebro:

```bash
cd ~/cerebro/meu-cerebro
claude
```

Peça:

```
Me entrevista e preenche o eu.md, uma pergunta por vez. Pergunte pelo que eu fiz de fato, não pelo que eu acho
que faço. No fim, me mostra o texto inteiro antes de salvar. Até 80 linhas.
```

Responda em português normal, como numa conversa. Quando ele mostrar o texto, corrija o que estiver errado e
diga "pode salvar".

Se você já tem o export do ChatGPT com a Memória copiada, pule este passo: o prompt 02 escreve o `eu.md` a partir
do histórico.

## Passo 3 · A primeira nota da empresa (15 min)

Escolha **uma** coisa que você explica toda hora para a IA: o fornecedor principal, a regra de troca, o
fechamento do mês. Na mesma conversa:

```
Me entrevista sobre o meu fornecedor principal (prazos, pedido mínimo, como pagar, o que costuma dar errado) e
cria a nota em empresa/clientes/ pelo modelo de _sistema/modelos/nota.md. Liga a nota na nota-porta
empresa/empresa.md. Depois roda o brain.py mapa e o brain.py validar.
```

Se nessa conversa aparecer uma decisão com um porquê ("parei de comprar a prazo porque..."), registre:

```
/decide parei de comprar a prazo do fornecedor porque o desconto à vista paga o capital de giro
```

Feche a entrega:

```
/close
```

O `/close` grava no `log/` o que foi feito e o que ficou pendente.

## Passo 4 · A prova (5 min)

Saia da conversa (`/exit`) e abra outra, do zero:

```bash
claude
```

Pergunte algo que só a sua empresa sabe:

```
/ask qual é o pedido mínimo do meu fornecedor principal?
```

A resposta tem de vir com o arquivo e a linha. No cérebro de exemplo, ela sai assim:

```
O pedido mínimo é R$ 3.000 (`empresa/clientes/distribuidora-bola-forte.md:13`).
```

Se veio, o cérebro funciona: uma conversa nova, sem você colar nada, achou o fato e mostrou de onde tirou.
Grave a versão:

```bash
python3 _sistema/brain.py commit -m "primeiro dia"
```

(No Windows, `python` no lugar de `python3`.)

## Passo 5 · Trazer o histórico inteiro (quando o export chegar)

Com os zips em `Dados/exports/`, rode na ordem, cada um numa conversa nova dentro do cérebro:

1. **[`prompts/01-exportar-historico.md`](../prompts/01-exportar-historico.md)**, a parte "O prompt": confere os
   exports e conta as conversas, sem ler o conteúdo.
2. **[`prompts/02-primeira-estrutura.md`](../prompts/02-primeira-estrutura.md)**: o principal. O Claude lê o
   histórico em partes, mostra os temas que mais aparecem, faz até 5 perguntas, **propõe a árvore de notas e
   espera o seu OK**, escreve as notas com a data de origem e o `eu.md`, e confere tudo com o validador.
   Assunto pessoal, de saúde e dado de cliente ficam de fora.
3. **[`prompts/03-decisoes-do-historico.md`](../prompts/03-decisoes-do-historico.md)**: garimpa as decisões
   que você já tomou e grava cada uma como proposta, para você aceitar ou recusar.

Abra cada arquivo, leia "Pré-requisitos", copie o bloco "O prompt" inteiro e cole no Claude Code.

## Passo 6 · Opcionais: Google Drive e ERP

- **[`prompts/04-google-drive.md`](../prompts/04-google-drive.md)**: lê pelo conector do Google Drive os 5 a 10
  documentos que são a "regra da casa" (tabela de preços, contrato, política de troca) e escreve uma nota curta
  para cada um. Só lê o Drive, nunca altera.
- **[`prompts/05-erp-mapa-de-dados.md`](../prompts/05-erp-mapa-de-dados.md)**: documenta onde mora cada
  informação no banco do seu sistema de gestão, com um usuário só de leitura e a senha fora do cérebro. Lê só
  a estrutura, nunca os dados.

Faça só se você usa essas ferramentas. O cérebro funciona sem elas.

## Se travar

| O que aconteceu | O que fazer |
|---|---|
| O export não chegou | Normal: pode levar dias. Siga com os passos 2 a 4, que não dependem dele. |
| O Claude não achou o fato no passo 4 | Confira se a nota foi criada (`python3 _sistema/brain.py buscar <palavra>`). Se não existe, refaça o passo 3. Se existe, rode `python3 _sistema/brain.py mapa` e pergunte de novo. |
| `/ask` não aparece ao digitar `/` | As skills não foram instaladas. Rode o instalador de novo numa pasta nova, ou copie a pasta `skills/` do kit para `.claude/skills/` na sua pasta pessoal. |
| O Claude diz que o kit não está instalado | Falta o `.segundo-cerebro.json` na sua pasta pessoal, ou o cérebro mudou de lugar. Crie o arquivo com `{"cerebro": "/caminho/do/meu-cerebro"}`. |
| O `validar` mostra `ERRO` | Leia a linha: ela diz o arquivo, a linha e o motivo. Peça ao Claude: "corrige os erros do brain.py validar e me mostra o diff". |
| O prompt 02 parou no meio | Rode de novo numa conversa nova. Ele confere o que já existe e não duplica. |
| A sessão ficou lenta ou confusa | `/clear` e comece uma conversa nova. O cérebro guarda o que importa; a conversa pode ir embora. |

## O que muda a partir de amanhã

O cérebro cresce um pouco a cada dia de uso. Ao terminar algo, `/close`. Ao decidir, `/decide`. Ao receber um
documento que importa, `/ingest`. Uma vez por semana, a revisão. O [capítulo 4](04-uso-diario.md) mostra cada
um.
