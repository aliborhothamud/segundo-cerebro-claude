# 9. De onde vem cada ideia

O método Central não foi inventado do zero. Quase toda decisão dele copia, adapta ou contraria uma ideia que
alguém publicou antes. Este capítulo mostra quem disse o quê, com link para o original, por dois motivos:

1. **Você pode conferir.** Se uma regra do método parecer estranha, a origem dela está aqui, e você julga por
   conta própria.
2. **Você sabe onde mexer.** Quando o método diverge da fonte, o capítulo diz por quê. Se o seu caso for
   diferente do nosso, é ali que você muda.

Regra deste capítulo: cada fonte foi aberta e lida no original em **10/11/2026**. Os trechos entre aspas estão
na língua do original; o resto é resumo nosso. Nada foi citado de memória.

As ideias que entraram na v1.1 (o guia de bolso, `Projetos/` em prateleiras com a ponte para o cérebro, o teste
de retomada e o módulo de marca e conteúdo) não vêm de uma fonte publicada: vêm do uso do método pelo autor, no
dia a dia. Por isso não têm seção aqui. Se você conhece uma fonte que diga o mesmo antes, mande (capítulo 8).

---

## 1. Andrej Karpathy: a "LLM Wiki"

**Quem / o quê.** Andrej Karpathy, pesquisador de IA, publicou um "arquivo de ideia" chamado *LLM Wiki*:
um texto feito para ser colado no seu agente de IA (o Claude Code é citado nominalmente), que então monta o
sistema com você.

**Link.** <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>. Criado em 04/04/2026.
Conferido em 10/11/2026.

**O que diz.**
- Em vez de a IA procurar trechos soltos nos documentos a cada pergunta, ela **constrói e mantém uma wiki
  em markdown** que fica entre você e as fontes. O conhecimento é "compiled once and then *kept current*".
- Três camadas: **fontes brutas**, que a IA lê mas nunca altera; **a wiki**, que a IA escreve; e **o
  esquema**, um arquivo como o `CLAUDE.md` que diz à IA como a wiki funciona.
- Três operações: **ingest** (fonte nova entra e atualiza várias páginas), **query** (pergunta respondida
  com citação, e a resposta boa pode virar página nova) e **lint** (revisão periódica atrás de contradição,
  página órfã, link que falta).
- Dois arquivos especiais: um `index.md`, catálogo com uma linha por página, e um `log.md`, cronológico e
  "append-only", com cabeçalho padronizado do tipo `## [2026-04-02] ingest | Article Title`. A wiki inteira é um
  repositório git. No uso dele, a IA fica aberta de um lado e o Obsidian do outro: "Obsidian is the IDE;
  the LLM is the programmer; the wiki is the codebase."

**Que decisão do método ela explica.** É a fonte mais direta da Central.
- Fontes brutas intocáveis → a pasta `Dados/`, ao lado do cérebro e fora dele.
- Ingest → a skill **`/ingest`** (original em `Dados/`, nota compilada em `referencias/`).
- Query → a skill **`/ask`**, que responde citando arquivo e linha.
- Lint → a skill **`/review-brain`**.
- `index.md` → o **`MAPA.md`**.
- `log.md` só-acréscimo com cabeçalho fixo → a pasta **`log/`**, com o mesmo formato de cabeçalho.
- Esquema → o **`CLAUDE.md`** do cérebro.
- Obsidian como janela de leitura, git por baixo → decisão fechada nº 1 do método.
- A ideia de que a IA faz o trabalho de manutenção que ninguém quer fazer → o Claude como jardineiro.

**Onde o método diverge.**
- Karpathy diz que você quase nunca escreve a wiki: "the LLM writes and maintains all of it". Na Central, o
  Claude **propõe** e você aprova: o `/review-brain` não edita nota sem o seu OK, e decisão que o Claude
  deduziu sozinho nasce com `status: proposta`. O motivo: num negócio, uma nota errada sobre um cliente custa
  mais que uma nota desatualizada sobre um livro.
- No texto dele, a própria IA atualiza o índice a cada ingest. Na Central, o `MAPA.md` é **gerado por um
  script** (`brain.py mapa`) e nunca editado à mão, e o formato do log é **cobrado por um validador**. Ver a
  seção 6: regra que não pode falhar vira código.
- O log da Central é dividido por mês (`log/AAAA-MM.md`) em vez de um arquivo único, para não crescer sem fim.

---

## 2. Andy Matuschak: notas "evergreen"

**Quem / o quê.** Andy Matuschak, pesquisador de ferramentas para pensar, mantém em público as próprias notas
de trabalho. A página central é sobre *evergreen notes*.

**Links.** <https://notes.andymatuschak.org/Evergreen_notes>, e as notas ligadas a ela:
[atomic](https://notes.andymatuschak.org/Evergreen_notes_should_be_atomic),
[concept-oriented](https://notes.andymatuschak.org/Evergreen_notes_should_be_concept-oriented),
[densely linked](https://notes.andymatuschak.org/Evergreen_notes_should_be_densely_linked),
[associative ontologies](https://notes.andymatuschak.org/Prefer_associative_ontologies_to_hierarchical_taxonomies)
e [About these notes](https://notes.andymatuschak.org/About_these_notes). As notas não têm data de
publicação (são revisadas continuamente). Conferido em 10/11/2026.

**O que diz.**
- "Evergreen notes are written and organized to evolve, contribute, and accumulate over time, across
  projects." Ele separa isso das notas passageiras, que a maioria das pessoas toma e esquece.
- Os princípios: notas **atômicas** (uma ideia por nota, por inteiro), **orientadas a conceito**, **densamente
  ligadas** entre si, preferindo **associação a hierarquia**, escritas primeiro para você mesmo.
- Ligar notas obriga a pensar em como as ideias se relacionam e, de quebra, faz você reler as antigas.

**Que decisão do método ela explica.**
- O **`[[wikilink]]`** como forma padrão de relacionar notas, e o validador tratando link quebrado como erro.
- Nota curta sobre uma coisa só (um cliente, um processo, uma decisão) em vez de documentão.

**Onde o método diverge.**
- Matuschak recomenda organizar "by concept (rather than by author, book, event, project, topic, etc)". A
  Central organiza **por empresa e assunto** (`empresa/clientes/`, `empresa/processos/`…). O motivo: o
  empresário pensa em "o cliente X" e "o processo de compras", não em conceitos abstratos, e a IA acha mais
  rápido o que está onde a pessoa esperaria. Os links continuam cruzando as pastas.
- A **nota-porta** (`empresa.md`, uma nota de entrada por área) não vem dele. Na página "About these notes"
  ele diz: "For now, there's no index or navigational aids". A Central acrescenta portas de entrada de
  propósito, porque quem chega ao cérebro com pressa (você no celular, ou a IA no início de uma sessão)
  precisa de um começo.

---

## 3. Niklas Luhmann: o Zettelkasten

**Quem / o quê.** Niklas Luhmann, sociólogo alemão, manteve por décadas um fichário de papel (o
*Zettelkasten*) e descreveu como ele funcionava num ensaio de 1981, *Kommunikation mit Zettelkästen. Ein
Erfahrungsbericht* (Westdeutscher Verlag).

**Links.** Tradução para o inglês de Manfred Kuehn, a que lemos por inteiro:
<http://luhmann.surge.sh/communicating-with-slip-boxes>. Tradução revisada, com a referência do original,
publicada em 05/04/2023: <https://zettelkasten.de/communications-with-zettelkastens/>. Conferido em 10/11/2026.

**O que diz.**
- Cada ficha tem um **número fixo**, e por isso pode ser citada de qualquer outra ficha: "Since all papers
  have fixed numbers, you can add as many references to them as you may want."
- Com o tempo, o fichário vira um parceiro de conversa que **não tem hierarquia**: "not hierarchy, and most
  certainly no linear structure like a book".
- Como não há ordem sistemática, ele precisa de um **registro de palavras-chave** "that we constantly
  update" para reencontrar as fichas.

**Que decisão do método ela explica.**
- **Link acima de pasta.** As pastas da Central são rasas e servem de prateleira; a relação entre as ideias
  mora nos links.
- O nome do arquivo funciona como o número fixo de Luhmann: o `[[wikilink]]` resolve pelo nome. Por isso,
  renomear nota quebra link, e o validador avisa.
- O registro de palavras-chave dele é o antepassado do `MAPA.md`.

**Onde o método diverge.** Luhmann não usava pastas nem categorias. A Central usa algumas, poucas e fixas,
porque o público dela não vai manter um sistema de numeração e porque o Obsidian e o Claude navegam melhor
com uma estrutura previsível. O índice é gerado por script, não mantido à mão.

---

## 4. Michael Nygard: registro de decisão (ADR) e o formato MADR

**Quem / o quê.** Michael Nygard, arquiteto de software, propôs em 2011 o *Architecture Decision Record*
(ADR): um arquivo curto por decisão importante, guardado junto com o projeto. Anos depois, a comunidade criou
o **MADR** (*Markdown Architectural Decision Records*), um modelo pronto em markdown.

**Links.**
- Nygard, *Documenting Architecture Decisions*, 15/11/2011:
  <https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions>.
- MADR, versão 4.0.0 (lançada em 17/09/2024): <https://adr.github.io/madr/>.
- Conferidos em 10/11/2026.

**O que diz.**
- Nygard: cada decisão tem **Título, Contexto, Decisão, Status e Consequências**, e as consequências incluem
  as negativas. Decisão pode estar "proposed" ou "accepted".
- Sobre decisão revertida: "we will keep the old one around, but mark it as superseded. (It's still
  relevant to know that it was the decision, but is no longer the decision.)"
- O problema que ele quer evitar: quem chega depois e não sabe o porquê de uma decisão acaba aceitando ou
  revertendo sem entender. "It's better to avoid either blind acceptance or blind reversal."
- Também dele: "Large documents are never kept up to date. Small, modular documents have at least a chance".
- O MADR acrescenta uma seção de **opções consideradas** ("Considered Options") e sugere guardar tudo numa
  pasta `docs/decisions`.

**Que decisão do método ela explica.**
- A pasta **`decisoes/`**, com uma decisão por arquivo e as seções `## Contexto`, `## Decisão`,
  `## Consequências` (Nygard) e `## Alternativas` (a "Considered Options" do MADR).
- **Decisão velha não se edita.** A nova carrega `substitui: [[decisao-antiga]]`.
- `status: proposta` para decisão que o Claude deduziu e você ainda não aceitou, o "proposed" de Nygard.

**Onde o método diverge.**
- Nygard numera em sequência (`adr-NNN.md`). A Central usa data + assunto (`AAAA-MM-DD-titulo.md`), que o
  empresário lê sem consultar tabela nenhuma.
- Nygard volta à decisão antiga para marcá-la como superada. A Central **não toca na antiga**: a ligação
  fica só na nova, pelo campo `substitui:`. Assim nada do que já foi decidido muda de texto, e a história
  inteira continua legível na ordem em que aconteceu.

---

## 5. Tiago Forte: Building a Second Brain e o método PARA (por contraste)

**Quem / o quê.** Tiago Forte popularizou a expressão "segundo cérebro" com o livro e o curso *Building a
Second Brain*. O método de organização dele se chama **PARA**.

**Links.**
- *The PARA Method*, publicado em 24/02/2023 e atualizado em 15/04/2026: <https://fortelabs.com/blog/para/>.
- Site do livro: <https://www.buildingasecondbrain.com/>.
- Conferidos em 10/11/2026.

**O que diz.**
- Toda informação cabe em quatro pastas: **Projects** ("short-term efforts … with a certain goal in mind"),
  **Areas** ("important parts of your work and life that require ongoing attention"), **Resources** (temas que
  interessam) e **Archives** (o que não está mais ativo).
- O princípio é **organizar por acionabilidade**, não por assunto: "organize it according to the projects
  and goals you are committed to right now". Ele critica as pastas por assunto amplo herdadas da escola
  ("Marketing", "Psychology"), que não ajudam quando você está no meio de um trabalho.
- PARA se apresenta como um sistema para "any type of digital information across any platform".

**Que decisão do método ela explica, por contraste.** A Central organiza **por empresa e assunto**, não por
acionabilidade. Para ser justo com o Forte: o PARA resolve muito bem o problema de quem precisa achar rápido o
material do projeto da semana, e a crítica dele às pastas genéricas vale também aqui. Por isso a Central não
tem pasta "Ideias" nem "Diversos". O que muda é o leitor e o que fica guardado:
- **Quem procura é a IA**, e ela busca por nome e assunto ("o que sabemos do cliente X?"). Se a nota
  mudasse de pasta toda vez que um projeto começa ou termina, a resposta dependeria de lembrar onde ela
  estava naquela semana.
- **O estado vive em outro lugar.** O que está ativo agora, a próxima ação e a tarefa ficam no log e, no
  módulo opcional, num gerenciador de tarefas. O cérebro guarda o que dura mais que um projeto: quem é o
  cliente, como funciona o processo, por que se decidiu algo.
- **Arquivar é um campo, não uma mudança de pasta.** `status: arquivado` no frontmatter faz o papel do
  "Archives" do PARA sem quebrar link nenhum.
- Ainda há uma concessão ao PARA: `empresa/projetos/` existe para o que tem começo, meio e fim.

---

## 6. Documentação oficial da Anthropic: memória, skills e hooks

**Quem / o quê.** As páginas oficiais do Claude Code que explicam como ele lê instruções (o `CLAUDE.md`),
como usa skills e como roda hooks.

**Links.** Nenhuma traz data de publicação; são documentação viva. Conferidas em 10/11/2026.
- Memória e `CLAUDE.md`: <https://code.claude.com/docs/en/memory>.
- Skills: <https://code.claude.com/docs/en/skills>.
- Hooks: <https://code.claude.com/docs/en/hooks-guide>.

**O que diz.**
- **Tamanho.** "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce
  adherence." Imports organizam, mas "don't reduce its context cost": o arquivo importado entra inteiro.
- **Imports com `@`.** Um `CLAUDE.md` pode puxar outro arquivo com `@caminho/do/arquivo`, até quatro níveis
  de profundidade.
- **Instrução não é trava.** O Claude trata o `CLAUDE.md` "as context, not enforced configuration". Para o
  que precisa acontecer sempre, a documentação manda usar hook: hooks dão "deterministic control: certain
  actions always happen rather than relying on the LLM to choose to run them."
- **Instrução boa é verificável:** "Use 2-space indentation" funciona melhor que "format code nicely".
- **Skills carregam sob demanda.** A `description` da skill é o que o Claude usa para decidir quando acioná-la,
  e o corpo dela "loads only when it's used".

**Que decisão do método ela explica.**
- **`CLAUDE.md` com menos de 200 linhas** e o **`eu.md` importado** com `@eu.md`, com teto de 80 linhas,
  porque o importado também pesa no contexto.
- **Regra que não pode falhar vira código** (decisão fechada nº 7). Hoje é o validador `brain.py validar`; na
  v2, vira hook. Frase no `CLAUDE.md` é pedido, não garantia.
- **As 6 skills** guardam os procedimentos longos (como registrar decisão, como ingerir fonte) fora do
  `CLAUDE.md`. A `description` bilíngue existe porque é ela que dispara a skill, e você pode pedir em
  português ou em inglês.

---

## 7. Pesquisa: arquivos de contexto ajudam o agente?

**Quem / o quê.** Thibaud Gloaguen, Niels Mündler-Sasahara, Mark Niklas Müller, Veselin Raychev e Martin
Vechev, *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?*, artigo no
arXiv.

**Link.** <https://arxiv.org/abs/2602.11988>. Versão 1 de 12/02/2026; a versão vigente na conferência é a 3,
de 29/09/2026. Conferido em 10/11/2026. Lemos o resumo da versão 3, não o artigo inteiro.

**O que diz.**
- Os autores testaram agentes de programação com e sem arquivos de contexto (o equivalente do `CLAUDE.md`).
  Resultado: o arquivo "does not generally improve task success rates", e o custo de processamento sobe mais
  de 20% em média.
- As **instruções** do arquivo são bem seguidas, mas as **descrições gerais do repositório**, "although
  popular and recommended by model providers, are not helpful".
- Conclusão deles: o arquivo é útil para dizer o que foge do padrão; o resto deve ser testado antes de entrar.

**Que decisão do método ela explica.**
- O `CLAUDE.md` da Central tem **regras, não descrição**: "decisão velha não se edita", "segredo não entra",
  "log só cresce". Ele não traz um tour do cérebro. Quem diz o que existe é o `MAPA.md`, que o Claude lê só
  quando precisa.

**Cuidado com a extrapolação.** O estudo mede agentes resolvendo tarefas de programação, não pessoas
consultando uma base de conhecimento. Ele apoia o desenho, mas não o prova para o nosso caso.

---

## 8. Pesquisa: "Context Rot", da Chroma

**Quem / o quê.** Kelly Hong, Anton Troynikov e Jeff Huber, relatório técnico da Chroma (empresa de banco de
dados para IA), *Context Rot: How Increasing Input Tokens Impacts LLM Performance*.

**Link.** <https://www.trychroma.com/research/context-rot> (o endereço antigo,
`research.trychroma.com/context-rot`, redireciona para este). Publicado em 14/07/2025. Conferido em
10/11/2026.

**O que diz.**
- Testaram 18 modelos, entre eles Claude 4, GPT-4.1, Gemini 2.5 e Qwen3. "Across all experiments, model
  performance consistently degrades with increasing input length."
- Informação parecida com a certa, mas errada, atrapalha: "Even a single distractor reduces performance".
- A conclusão aponta para a "context engineering: the careful construction and management of a model's
  context window".

**Que decisão do método ela explica.**
- **`CLAUDE.md` pequeno** e **`eu.md` com teto**: tudo o que entra em toda sessão compete pela atenção do
  modelo.
- O **`/ask` busca antes de responder** (`brain.py buscar`) e lê só os trechos relevantes, em vez de despejar
  o cérebro inteiro na conversa.
- **Nota velha é arquivada ou substituída, não deixada solta**: nota desatualizada é exatamente o tipo de
  "distrator" que o relatório mede.

**Cuidado com a extrapolação.** Os testes são de achar e repetir informação em textos longos. Indicam a
direção (menos contexto e mais limpo), não um número de linhas.

---

## 9. "Docs as code" (Write the Docs)

**Quem / o quê.** O guia da comunidade Write the Docs sobre tratar documentação com as ferramentas de
software.

**Link.** <https://www.writethedocs.org/guide/docs-as-code/>. A página não traz data de publicação.
Conferido em 10/11/2026.

**O que diz.** "Docs as Code" é a filosofia de escrever documentação "with the same tools as code": controle
de versão (git), texto simples em markdown, revisão e **testes automáticos**.

**Que decisão do método ela explica.** O cérebro é uma pasta de markdown num repositório git, e a qualidade
dele é conferida por um validador que roda sozinho, não pela sua memória. O próprio kit roda testes em Mac,
Windows e Linux a cada mudança.

---

## Resumo: fonte → decisão

| Fonte | Decisão do método que ela explica | Onde a Central diverge |
|---|---|---|
| Karpathy, *LLM Wiki* (2026) | `Dados/` intocável; `/ingest`, `/ask`, `/review-brain`; `MAPA.md`; `log/` só-acréscimo; `CLAUDE.md` como esquema; Obsidian como janela; o Claude como jardineiro | O Claude propõe e você aprova; o mapa e o log são cobrados por script; log mensal |
| Matuschak, *Evergreen notes* | Wikilinks, link quebrado é erro, nota curta sobre uma coisa só | Organiza por empresa e assunto, não por conceito; nota-porta como entrada |
| Luhmann, *Zettelkasten* (1981) | Link acima de pasta; nome do arquivo como endereço fixo; índice como registro | Usa poucas pastas fixas; índice gerado |
| Nygard, ADR (2011) + MADR 4.0.0 | `decisoes/`, uma por arquivo; Contexto/Decisão/Consequências/Alternativas; `status: proposta` | Data no nome em vez de número; a decisão antiga nunca é tocada, o `substitui:` fica na nova |
| Forte, *PARA* / *Building a Second Brain* | Por contraste: organização por empresa e assunto; nada de pasta "Diversos" | Estado e próxima ação ficam fora do cérebro; arquivar é campo, não pasta |
| Anthropic, docs de memória, skills e hooks | `CLAUDE.md` < 200 linhas; `@eu.md`; 6 skills sob demanda com `description` bilíngue; regra crítica vira código | — |
| Gloaguen et al., *Evaluating AGENTS.md* (2026) | `CLAUDE.md` com regras, não descrição; o mapa fica fora dele | Estudo é sobre programação; extrapolamos com cuidado |
| Hong, Troynikov e Huber, *Context Rot* (2025) | Contexto pequeno; `/ask` busca antes de ler; nota velha não fica solta | Estudo é sobre tarefas de busca; dá a direção, não o número |
| Write the Docs, *Docs as Code* | Markdown + git + validador + testes automáticos | — |
