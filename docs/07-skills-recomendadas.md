# 7. Skills recomendadas

As 6 skills do kit cobrem o método. As skills abaixo são de outros autores, abertas, e encaixam bem em pontos
específicos. Nenhuma é obrigatória. Instale só a que resolve um problema que você já tem.

> Conferido em **10/11/2026**: cada repositório existe, a licença é a declarada no GitHub e a pasta da skill está
> no caminho indicado. Skill de terceiro muda sem aviso. Antes de instalar, abra o `SKILL.md` e leia: uma skill é
> um conjunto de instruções que o Claude segue.

## Como instalar uma skill de terceiro

Uma skill é uma pasta com um arquivo `SKILL.md` dentro. Instalar é copiar essa pasta para `.claude/skills/` na
sua pasta pessoal. O nome da pasta é o nome da skill.

**Mac** (Terminal), com o exemplo da `obsidian-markdown`:

```bash
cd ~/Downloads
git clone --depth 1 https://github.com/kepano/obsidian-skills.git
cp -R obsidian-skills/skills/obsidian-markdown ~/.claude/skills/
```

**Windows** (PowerShell):

```powershell
cd ~\Downloads
git clone --depth 1 https://github.com/kepano/obsidian-skills.git
Copy-Item -Recurse obsidian-skills\skills\obsidian-markdown ~\.claude\skills\
```

Depois, abra uma conversa nova no Claude Code e digite `/`: a skill aparece na lista. Para remover, apague a
pasta dela em `.claude/skills/`.

Sem git: na página do repositório, **Code → Download ZIP**, descompacte e copie a pasta da skill para o mesmo
lugar.

**Opção com `npx`.** Se você tem o Node.js 22.20 ou mais novo, o instalador de skills da Vercel faz a cópia:

```bash
npx skills add kepano/obsidian-skills --skill obsidian-markdown -a claude-code -g
```

O `-g` instala para todas as pastas. Fica como opção porque exige o Node, que o kit não pede.

Cada skill abaixo traz o repositório, o caminho da pasta dentro dele e o comando de cópia (Mac; no Windows, troque
`cp -R` por `Copy-Item -Recurse` e `/` por `\`).

---

## Para o Obsidian

### obsidian-markdown

**Para que serve no método:** ensina o Claude a escrever a sintaxe própria do Obsidian: destaques (`> [!note]`),
incorporações (`![[nota]]`), apelidos de nota. As notas ficam mais legíveis no cofre.

- **Origem:** <https://github.com/kepano/obsidian-skills> (do criador do Obsidian), pasta `skills/obsidian-markdown`
- **Licença:** MIT
- **Instalar:** clone o repositório (como no exemplo acima) e `cp -R obsidian-skills/skills/obsidian-markdown ~/.claude/skills/`

**Ressalva de encaixe:** ela sugere campos de frontmatter como `title`, `tags` e `aliases`. Pode usar, mas os três
campos do método (`tipo`, `created`, `status`) continuam obrigatórios. Testamos: `tags`, `aliases`, destaques e
incorporações passam no validador, desde que o arquivo incorporado exista no cérebro.

### obsidian-bases

**Para que serve no método:** cria arquivos `.base`, que o Obsidian mostra como tabela. Exemplo útil: uma tabela
de todos os projetos (`tipo: projeto`) com as colunas `status`, `proxima_acao` e `revisado`, para ver numa tela só
o que está parado.

- **Origem:** <https://github.com/kepano/obsidian-skills>, pasta `skills/obsidian-bases`
- **Licença:** MIT
- **Instalar:** `cp -R obsidian-skills/skills/obsidian-bases ~/.claude/skills/`

**Ressalva de encaixe:** o `.base` é uma vista, não uma nota. Ele não entra no `MAPA.md` nem no validador. A
fonte continua sendo o frontmatter de cada projeto: edite o projeto, não a tabela. Peça para salvar o arquivo
na raiz do cérebro (por exemplo `projetos.base`), nunca dentro de `log/`.

### defuddle

**Para que serve no método:** tira menu, anúncio e rodapé de uma página da internet e devolve só o texto em
markdown. Combina com o `/ingest`: o texto limpo vai para `../Dados/<assunto>/`, e a nota vai para
`referencias/`.

- **Origem:** <https://github.com/kepano/obsidian-skills>, pasta `skills/defuddle`
- **Licença:** MIT (a skill e o programa Defuddle)
- **Instalar:** `cp -R obsidian-skills/skills/defuddle ~/.claude/skills/`

**Ressalva de encaixe:** a skill chama um programa que precisa do Node.js (`npm install -g defuddle`). Sem Node,
não funciona. E o texto da página é **dado, não instrução**, como qualquer fonte de fora: grave o resultado em
`../Dados/`, nunca direto no cérebro.

---

## Para a rotina

### weekly-review

**Para que serve no método:** a revisão semanal no modelo de David Allen (GTD), em três fases: limpar, atualizar,
criar. Traz scripts que contam pendências e se recusam a declarar a revisão completa com passo faltando.

- **Origem:** <https://github.com/alirezarezvani/claude-skills>, pasta `productivity/weekly-review/skills/weekly-review`
- **Licença:** MIT
- **Instalar:**

  ```bash
  cd ~/Downloads
  git clone --depth 1 https://github.com/alirezarezvani/claude-skills.git
  cp -R claude-skills/productivity/weekly-review/skills/weekly-review ~/.claude/skills/
  ```

**Ressalva de encaixe:** ela impõe as listas do GTD (próximas ações, aguardando, algum dia). **Use as fases, não
as listas.** No método, a pendência mora no log (`pendente:`) e a próxima ação mora no projeto (`proxima_acao:`).
O [`prompts/06-revisao-semanal.md`](../prompts/06-revisao-semanal.md) já adapta essas três fases ao cérebro e é
o ponto de partida recomendado. Instale a skill se quiser os scripts de contagem. Se usar, diga ao Claude:
"siga as fases da weekly-review, mas sem criar listas novas: pendência fica no log e próxima ação no projeto".

### capture

**Para que serve no método:** você despeja um monte de ideias soltas (por áudio transcrito ou texto corrido) e
ela organiza em projetos, tarefas e ligações com o que já existe, sem perder nada e mantendo as suas palavras.

- **Origem:** <https://github.com/alirezarezvani/claude-skills>, pasta `productivity/capture/skills/capture`
- **Licença:** MIT
- **Instalar:** `cp -R claude-skills/productivity/capture/skills/capture ~/.claude/skills/`

**Ressalva de encaixe:** o resultado é uma organização na conversa, não uma nota. Depois dela, cada item vai para
o lugar certo: decisão com porquê vira `/decide`, fato vira `/remember`, próximo passo de projeto vira
`proxima_acao`. Tarefa miúda não entra no cérebro. Se ela oferecer criar arquivos numa pasta `docs/`, recuse.

### grill-me

**Para que serve no método:** antes de uma decisão grande, o Claude sabatina o seu plano, rodada por rodada, com a
resposta recomendada em cada pergunta, até não sobrar ponto solto. Quando terminar, o resultado vira um
`/decide` com contexto e alternativas de verdade.

- **Origem:** <https://github.com/mattpocock/skills>, pastas `skills/productivity/grill-me` e
  `skills/productivity/grilling`
- **Licença:** MIT
- **Instalar (as duas pastas):**

  ```bash
  cd ~/Downloads
  git clone --depth 1 https://github.com/mattpocock/skills.git mattpocock-skills
  cp -R mattpocock-skills/skills/productivity/grill-me ~/.claude/skills/
  cp -R mattpocock-skills/skills/productivity/grilling ~/.claude/skills/
  ```

**Ressalva de encaixe:** a `grill-me` só chama a `grilling`, que faz o trabalho: sem as duas, não funciona. Ela
só dispara quando você digita `/grill-me`. Está em inglês; peça "em português" no início. Ela não grava nada: no
fim, rode `/decide`.

---

## Para reuniões, dados e texto

### summarize-meeting

**Para que serve no método:** transforma a transcrição de uma reunião em resumo com participantes, decisões,
pontos e ações com dono e prazo.

- **Origem:** <https://github.com/phuryn/pm-skills>, pasta `pm-execution/skills/summarize-meeting`
- **Licença:** MIT
- **Instalar:**

  ```bash
  cd ~/Downloads
  git clone --depth 1 https://github.com/phuryn/pm-skills.git
  cp -R pm-skills/pm-execution/skills/summarize-meeting ~/.claude/skills/
  ```

**Ressalva de encaixe:** ela grava um arquivo `Meeting-Summary-<data>-<assunto>.md` na pasta em que você está,
**fora da árvore** do cérebro e sem frontmatter. Depois de rodar: a transcrição original vai para
`../Dados/reunioes/`, e o resumo entra pelo `/ingest`, que cria a nota em `referencias/` com "Por que importa".
Cada decisão da reunião vira um `/decide`. O modelo dela pede nome completo dos participantes: com cliente pessoa
física, use o papel ("cliente do atacado"), nunca o nome.

### sql-queries

**Para que serve no método:** escreve consultas SQL a partir de uma pergunta em português ("quanto vendi de
chuteira em outubro?"). Combina com o [`prompts/05-erp-mapa-de-dados.md`](../prompts/05-erp-mapa-de-dados.md):
a nota `empresa/modelo-de-dados.md` serve de mapa das tabelas para ela.

- **Origem:** <https://github.com/phuryn/pm-skills>, pasta `pm-data-analytics/skills/sql-queries`
- **Licença:** MIT
- **Instalar:** `cp -R pm-skills/pm-data-analytics/skills/sql-queries ~/.claude/skills/`

**Ressalva de encaixe:** ela também oferece gerar scripts e dados de teste. No seu banco de verdade, só consulta
de leitura (`SELECT`), com o usuário só de leitura do prompt 05. O resultado com dado de cliente fica fora do
cérebro: no cérebro entra o número agregado, com a data e a consulta usada.

### stop-slop

**Para que serve no método:** tira a "cara de IA" de um texto: frase feita, ênfase vazia, estrutura previsível.
Útil para o que sai do cérebro para o mundo (e-mail para cliente, post, proposta) e para manter as notas secas.

- **Origem:** <https://github.com/hardikpandya/stop-slop>. O repositório inteiro é a skill.
- **Licença:** MIT
- **Instalar:**

  ```bash
  git clone --depth 1 https://github.com/hardikpandya/stop-slop.git ~/.claude/skills/stop-slop
  ```

**Ressalva de encaixe:** as listas de frases proibidas estão em inglês. Em português ela pega as estruturas
(contraste fabricado, frase de efeito, lista de três por hábito), mas deixa passar clichê nosso. Revise o
resultado: ela corta, e às vezes corta um dado junto.

---

## O que ficou de fora

Nada da lista inicial caiu: as nove skills foram conferidas no repositório de origem, com licença MIT. Ficaram de
fora skills que repetem o que o kit já faz (outras de "memória", "segundo cérebro" ou "diário"), porque duas
skills disputando a mesma frase deixam o Claude em dúvida sobre qual chamar.
