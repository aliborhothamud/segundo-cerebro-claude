---
tipo: nota
created: 2026-11-08
status: ativo
descricao: Guia de bolso do Tadeu: onde abrir cada conversa, as frases que funcionam, onde cada coisa mora e o que nunca fazer.
---

# Comece aqui

Guia de bolso do cérebro da Quadra Viva. Lê em 2 minutos. Se algo aqui ficar velho, diga ao Claude "atualiza o
guia de bolso".

## 1. Onde abrir a conversa
| Quero… | Abro o Claude Code em |
|---|---|
| pensar, decidir, perguntar sobre a loja, fazer a pauta de conteúdo | esta pasta (o cérebro) |
| mexer no robô de estoque que o sobrinho fez | `../Projetos/automacoes/robo-de-estoque` |
| ver salário das funcionárias ou a margem por fornecedor | `../Privado/` |

As skills funcionam de qualquer pasta: elas acham o cérebro sozinhas.

## 2. O que pedir (frases que funcionam)
| Eu digo | Acontece |
|---|---|
| "decidi X porque Y" ou `/decide` | a decisão vira um arquivo em `decisoes/`, com o porquê |
| "o que a gente decidiu sobre frete?" ou `/ask` | resposta só com o que está escrito, citando arquivo e linha |
| "lembra que a Bola Forte fecha pedido na quarta" ou `/remember` | fato vai para `memoria/`; preferência minha vai para o [[eu]] |
| "guarda esse contrato" + PDF, ou `/ingest` | o PDF vai para `../Dados/`, a nota com o porquê vai para `referencias/` |
| "fecha a entrega" ou `/close` | o que foi feito, decidido e ficou pendente entra no log do mês |
| "revisa o cérebro" ou `/review-brain` | faxina: links quebrados, notas soltas, projetos parados; nada muda sem o meu OK |

## 3. Onde cada coisa mora
- **Conhecimento** da loja (clientes, produtos, processos, decisões): aqui. Marketing: [[quadra-viva]].
- **Código:** `../Projetos/` (hoje só o robô de estoque).
- **Bruto** (export, PDF do contador, planilha do PDV): `../Dados/`.
- **Vídeo, foto e referência de conteúdo:** no Drive, `Quadra Viva / Criativos`; aqui só o índice, [[criativos]].
- **Sensível:** `../Privado/`.

## 4. Nunca
- Repositório de código dentro do cérebro (o validador acusa).
- Vídeo ou foto dentro do cérebro: vai para o Drive (o validador avisa acima de 5 MB).
- CPF, telefone ou endereço de cliente em qualquer nota.
- Editar entrada antiga do log ou decisão antiga: correção vira entrada nova.

## 5. Projeto novo, em 3 passos
1. "Cria a nota do projeto X": nasce `empresa/projetos/x.md`, com a próxima ação, e uma linha no [[empresa]].
2. Tem código? Repositório em `../Projetos/<prateleira>/<nome>`, com uma linha no `CLAUDE.md` dele apontando a
   nota do projeto aqui.
3. "Fecha a entrega: projeto X começou" (`/close`).
