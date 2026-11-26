---
tipo: nota
created: 2026-11-10
status: ativo
descricao: Guia de bolso: onde abrir cada conversa, as frases que funcionam, onde cada coisa mora e o que nunca fazer. Lê em 2 minutos.
---

# Comece aqui

Guia de bolso do seu cérebro. Lê em 2 minutos. Se algo aqui ficar velho, diga ao Claude "atualiza o guia de
bolso".

## 1. Onde abrir a conversa
| Quero… | Abro o Claude Code em |
|---|---|
| pensar, planejar, decidir, perguntar sobre a empresa | esta pasta (o cérebro) |
| mexer num site, app ou automação | o repositório, em `../Projetos/<prateleira>/<repo>` |
| tratar do sensível (salário, contrato com valor, saúde) | `../Privado/` |

As skills funcionam de qualquer pasta: elas acham o cérebro sozinhas.

## 2. O que pedir (frases que funcionam)
| Você diz | Acontece |
|---|---|
| "decidi X porque Y" ou `/decide` | a decisão vira um arquivo em `decisoes/`, com o porquê |
| "o que a gente decidiu sobre Y?" ou `/ask` | resposta só com o que está escrito, citando arquivo e linha |
| "lembra que…" ou `/remember` | preferência vai para o [[eu]] (com o diff antes); fato vai para `memoria/` |
| "guarda essa fonte" + link ou PDF, ou `/ingest` | o original vai para `../Dados/`, a nota com o porquê vai para `referencias/` |
| "fecha a entrega" ou `/close` | o que foi feito, decidido e ficou pendente entra no log do mês |
| "revisa o cérebro" ou `/review-brain` | faxina: links quebrados, notas soltas, projetos parados; nada muda sem o seu OK |

## 3. Onde cada coisa mora
- **Conhecimento** (quem é o cliente, como o processo funciona, por que se decidiu): aqui.
- **Código:** um repositório por projeto em `../Projetos/`, fora daqui.
- **Bruto** (export, PDF, planilha, dado do sistema): `../Dados/`.
- **Arquivo pesado** (vídeo, foto, criativo): na nuvem (ex.: Google Drive); aqui fica só o caminho.
- **Sensível:** `../Privado/`.

## 4. Nunca
- Repositório de código dentro do cérebro (o validador acusa).
- Arquivo pesado dentro do cérebro: deixa o Obsidian lento (o validador avisa acima de 5 MB).
- Senha, token, CPF ou dado pessoal de cliente em qualquer nota.
- Editar entrada antiga do log ou decisão antiga: correção vira entrada nova.

## 5. Projeto novo, em 3 passos
1. Diga "cria a nota do projeto X": nasce a nota em `projetos/`, com a próxima ação, e uma linha na nota-porta
   da empresa.
2. Tem código? Crie o repositório em `../Projetos/<prateleira>/<nome>` e ponha no `CLAUDE.md` dele uma linha
   apontando a nota do projeto aqui no cérebro.
3. Diga "fecha a entrega: projeto X começou" (`/close`) para a primeira linha no log.
