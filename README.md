# segundo-cerebro-claude

Um kit aberto para montar a memória da sua empresa numa pasta de arquivos de texto que o Claude Code lê,
escreve e confere. Você conversa em português; o Claude registra decisões, fontes e entregas no lugar certo.
Você lê tudo no Obsidian, e o GitHub guarda as versões. O método se chama **Central**.

## Para quem é

Para o empresário ou profissional que já usa o Claude Code e não é programador. Se você repete o contexto da
empresa a cada conversa nova, ou se a IA esquece o que vocês decidiram na semana passada, o kit resolve isso.
Funciona no Mac e no Windows (e no Linux).

## O que você tem no fim do primeiro dia

- Uma pasta `meu-cerebro/` com o seu `eu.md` (quem você é e como quer a resposta) e as primeiras notas da empresa.
- Um guia de bolso, o `COMECE-AQUI.md`: onde abrir cada conversa, as frases que funcionam e o que nunca fazer.
- O Claude Code abrindo toda conversa já sabendo disso, sem você colar nada.
- Seis comandos novos no Claude Code: `/close`, `/decide`, `/ingest`, `/ask`, `/remember` e `/review-brain`.
- Um validador que confere o cérebro inteiro em um segundo: `0 erro(s)`.
- O cérebro aberto no Obsidian, com o grafo das ligações entre as notas.
- Uma prova: numa conversa nova, você pergunta algo da empresa e a resposta vem com o arquivo e a linha de onde saiu.

## Como as peças se ligam

```
                         você (em português)
                                 │
                                 ▼
  ┌──────────────────────┐   escreve    ┌─────────────────────────────────────┐
  │ Claude Code          │ ───────────▶ │ meu-cerebro/   (arquivos markdown)  │
  │ + 6 skills           │ ◀─────────── │ CLAUDE.md · eu.md · MAPA.md         │
  │ + brain.py (valida)  │     lê       │ empresa/ decisoes/ referencias/     │
  └──────────────────────┘              │ log/ memoria/                       │
                                        └──────────────┬──────────────────────┘
                                                       │
                              ┌────────────────────────┴───────────┐
                              │ abre a pasta                       │ git push (cada versão guardada)
                              ▼                                    ▼
                      ┌───────────────┐                 ┌─────────────────────┐
                      │ Obsidian      │                 │ GitHub              │
                      │ (você lê e    │                 │ repositório PRIVADO │
                      │  vê o grafo)  │                 └─────────┬───────────┘
                      └───────────────┘                           │ conector (só leitura)
                                                       ┌──────────┴──────────┐
                                                       ▼                     ▼
                                                   claude.ai              ChatGPT

  Ao lado do cérebro, FORA dele e FORA do git dele:
     Projetos/ o código, um repositório por projeto, em prateleiras (apps/, clientes/...)
     Dados/    o bruto (exports dos chats, PDFs, planilhas)
     Privado/  o sensível (salário, margem, dado pessoal de cliente)
```

Uma fonte da verdade só: a pasta. O Obsidian e as outras IAs leem; quem escreve é o Claude Code, com o seu OK.

## Início rápido

**Pré-requisitos:** Claude Code instalado e logado · Python 3.9 ou mais novo · git · Obsidian · conta no GitHub.
O [capítulo 2](docs/02-instalar.md) mostra como checar cada um.

**Mac** (no Terminal):

```bash
git clone https://github.com/aliborhothamud/segundo-cerebro-claude.git
cd segundo-cerebro-claude
python3 sistema/instalar.py
```

**Windows** (no PowerShell):

```powershell
git clone https://github.com/aliborhothamud/segundo-cerebro-claude.git
cd segundo-cerebro-claude
python sistema\instalar.py
```

O instalador faz cinco perguntas (onde criar, quantas empresas, o nome, se instala as skills, se agenda a
sincronia), cria `Projetos/`, `Dados/` e `Privado/` ao lado do cérebro e termina com:

```
ok  brain.py validar: Resumo: 0 erro(s), 0 aviso(s) em 22 arquivo(s) .md.

== Pronto. Próximos passos ==
```

Depois, leia o `COMECE-AQUI.md` que nasceu no cérebro (2 minutos) e siga o [capítulo 3](docs/03-primeiro-dia.md):
em menos de uma hora o Claude já responde sobre a sua empresa citando a fonte.

Quer ver um cérebro pronto antes? A pasta [`exemplo/`](exemplo/) é o cérebro de uma loja de esportes fictícia,
com decisões, processos, log, memória, o módulo de marca e conteúdo e uma rodada do teste de retomada.

## Os capítulos

| # | Capítulo | O que resolve |
|---|---|---|
| 1 | [O método](docs/01-o-metodo.md) | As peças do cérebro, a regra de cada uma e os 4 princípios |
| 2 | [Instalar](docs/02-instalar.md) | Mac e Windows, passo a passo, e os problemas comuns |
| 3 | [O primeiro dia](docs/03-primeiro-dia.md) | Do cérebro vazio à primeira resposta com fonte |
| 4 | [Uso diário](docs/04-uso-diario.md) | As 6 skills, o log, a revisão semanal, a próxima ação dos projetos |
| 5 | [Obsidian](docs/05-obsidian.md) | Abrir como cofre, ler o grafo, o que não pôr lá dentro |
| 6 | [GitHub e outras IAs](docs/06-github-e-multi-ia.md) | Repositório privado, sincronia, claude.ai e ChatGPT lendo o mesmo cérebro |
| 7 | [Skills recomendadas](docs/07-skills-recomendadas.md) | Skills de terceiros que encaixam no método |
| 8 | [Próximos passos](docs/08-proximos-passos.md) | Tarefas no Notion, equipe e sócios, travas, a camada de Operações |
| 9 | [De onde vem cada ideia](docs/09-de-onde-vem-cada-ideia.md) | As fontes do método, com link e onde ele diverge |

## Os pedidos prontos (`prompts/`)

Para colar no Claude Code aberto no cérebro. Cada um diz para que serve, o que preparar, o que esperar e como
conferir.

| # | Pedido | Quando |
|---|---|---|
| 1 | [Exportar o histórico](prompts/01-exportar-historico.md) | No primeiro dia: baixar o histórico do ChatGPT e do claude.ai |
| 2 | [Primeira estrutura](prompts/02-primeira-estrutura.md) | Quando o export chegar: o `eu.md` e as primeiras notas da empresa |
| 3 | [Decisões do histórico](prompts/03-decisoes-do-historico.md) | Depois do 2: as decisões que você já tomou, com o porquê |
| 4 | [Google Drive](prompts/04-google-drive.md) | Opcional: as "regras da casa" que estão em documentos |
| 5 | [Mapa de dados do sistema](prompts/05-erp-mapa-de-dados.md) | Opcional: onde mora cada dado no sistema da empresa |
| 6 | [Revisão semanal](prompts/06-revisao-semanal.md) | Toda semana, 20 a 30 minutos |
| 7 | [Teste de retomada](prompts/07-teste-de-retomada.md) | Uma vez por mês: o cérebro basta para retomar um assunto? Meta 9/10 |
| 8 | [Marca e conteúdo](prompts/08-marca-e-conteudo.md) | Opcional: marcas, personas, formatos e o índice dos criativos do Drive |

## O que tem no kit

```
segundo-cerebro-claude/
├── docs/       o tutorial (este README aponta para cada capítulo)
├── template/   o cérebro vazio que o instalador copia
├── exemplo/    um cérebro de exemplo, já preenchido
├── prompts/    pedidos prontos para colar no Claude Code
├── skills/     as 6 skills
├── sistema/    brain.py (o núcleo), instalar.py, sincronizar.py
└── testes/     testes automáticos (rodam no Mac, Windows e Linux a cada mudança)
```

## Licença

- Código (`sistema/`, `skills/`, `testes/`): MIT, no arquivo [`LICENSE`](LICENSE).
- Texto (`docs/`, `exemplo/`, `prompts/`, `template/`): CC BY 4.0, no arquivo [`LICENSE-DOCS.md`](LICENSE-DOCS.md).
  Pode copiar, adaptar e usar comercialmente, com crédito.

## Crédito

Criado por **Ali Hamud · Montaha Labs**.
