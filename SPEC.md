# SPEC — segundo-cerebro-claude (v1.1)

Fonte única do que este repo é. Todo agente que trabalha aqui lê este arquivo inteiro antes de escrever.

## O que é
Um kit aberto (MIT no código, CC BY 4.0 no texto) e um tutorial **em português** para montar um segundo cérebro
com **Claude Code + Obsidian + git/GitHub**, no método chamado **Central**. Público: empresário ou profissional que
usa o Claude Code mas não é dev. Funciona em **macOS e Windows** (e Linux de brinde).
Autor: Ali Hamud (Montaha Labs). Nunca citar o empregador do autor, clientes, nomes reais de terceiros ou caminhos pessoais.

## Decisões fechadas (não reabrir)
1. Núcleo: pasta de markdown + git + Claude Code + Obsidian (Obsidian é a janela de leitura; o cérebro nunca depende dele).
2. Notion é módulo opcional (v1.1), só para tarefas. Slack fora.
3. Multi-IA (ChatGPT e claude.ai) lê o cérebro pelo conector do GitHub; nada de segunda fonte da verdade.
4. Documentação **só em português**. Skills com **nomes em inglês** e `description` **bilíngue** (gatilhos em PT e EN).
5. Instalador **em Python** (3.9+, só biblioteca padrão), o mesmo para Mac e Windows.
6. v1 = núcleo. v1.1 = Notion + guia multi-IA. v2 = travas (hooks), sincronia robusta. Equipe/sócios: fora da v1
   (o capítulo só aponta os 3 desenhos: repo único, brains separados, híbrido).
7. Regra que não pode falhar vira código (validador), não frase.

## O que a v1.1 trouxe (11/11/2026)
Sem reabrir nenhuma decisão acima: (a) o guia de bolso `COMECE-AQUI.md` na raiz do cérebro; (b) `Projetos/` ao lado
do cérebro, em prateleiras, com a ponte repo↔cérebro de uma linha no `CLAUDE.md` de cada repo (a injeção automática
da nota-porta por hook fica na v2); (c) o teste de retomada (prompt 07 + modelo `retomada.md`); (d) o módulo
opcional de marca e conteúdo (prompt 08 + modelos `marca.md`, `persona.md`, `formato.md`); (e) a camada de
Operações descrita como próximo passo (cap. 8), sem código. O módulo Notion da decisão 6 continua pendente.

## Layout do repo
```
segundo-cerebro-claude/
├── README.md                 vitrine + início rápido (PT)
├── LICENSE                   MIT (código)
├── LICENSE-DOCS.md           CC BY 4.0 (texto de docs/ e exemplo/)
├── SPEC.md                   este arquivo
├── docs/                     o tutorial, em capítulos numerados (PT)
├── template/                 o cérebro vazio que o instalador copia
├── exemplo/                  um cérebro de exemplo, de um empresário fictício, já preenchido
├── prompts/                  pedidos prontos para colar no Claude Code (concebidos com a skill prompt-master)
├── skills/                   as 6 skills (uma pasta cada, com SKILL.md)
├── sistema/                  brain.py (núcleo), instalar.py, sincronizar.py
├── testes/                   unittest (python -m unittest discover -s testes)
└── .github/workflows/testes.yml   CI em ubuntu, macos e windows, Python 3.9 e 3.12
```

## A árvore do cérebro (template/ e exemplo/ seguem exatamente isto)
```
<cerebro>/                    ← o vault (abre no Obsidian; repo git privado)
├── CLAUDE.md                 regras da casa, < 200 linhas, importa @eu.md, liga [[COMECE-AQUI]]
├── COMECE-AQUI.md            guia de bolso para a pessoa (tipo: nota): onde abrir conversa, frases das 6 skills,
│                             onde cada coisa mora, o que nunca fazer, projeto novo em 3 passos; lê em 2 min
├── eu.md                     quem é a pessoa e como quer a resposta (≤ 80 linhas)
├── MAPA.md                   índice gerado (brain.py mapa); nunca editar à mão
├── empresa/                  clientes/ produtos/ processos/ projetos/  (+ nota-porta empresa.md)
│   └── marketing/            OPCIONAL (prompt 08): marcas/ personas/ formatos/ aprendizados.md criativos.md
├── decisoes/                 AAAA-MM-DD-titulo.md, uma por arquivo
├── referencias/              fonte de fora compilada
├── log/                      AAAA-MM.md, só acréscimo
├── memoria/                  o que a IA aprendeu e vale pra sempre
├── _sistema/                 brain.py + modelos/ (a pessoa não mexe)
│   └── modelos/              decisao.md, referencia.md, nota.md, projeto.md, retomada.md,
│                             marca.md, persona.md, formato.md
├── .obsidian/                app.json com exclusão de _sistema/ e node_modules
└── .gitignore
Ao lado do cérebro, FORA dele e fora do git dele:
  Projetos/  (código: um repo git por projeto, em prateleiras como apps/ clientes/ _rascunhos/ _terceiros/;
              sem CLAUDE.md na pasta nem nas prateleiras, porque todo repo herdaria)
  Dados/     (bruto; o gabarito do teste de retomada mora em Dados/retomada/)
  Privado/   (sensível)
```
Mais de uma empresa: `areas/<empresa>/` no lugar de `empresa/` (o instalador pergunta).

## Formatos (o validador cobra)
- **Frontmatter** obrigatório em toda nota fora de `log/` e dos README: `tipo`, `created` (AAAA-MM-DD), `status`
  (`ativo|rascunho|arquivado|proposta`). `tipo` ∈ `nota|projeto|area|decisao|referencia|perfil|memoria|marca|persona|formato`
  (os 3 últimos são do módulo de marketing).
- **Wikilink** `[[nome]]` resolve pelo nome do arquivo sem `.md` (ou `[[nome|rótulo]]`); link que não resolve = erro.
- **Log:** `log/AAAA-MM.md`; entrada = cabeçalho `## [AAAA-MM-DD HH:MM] <assunto> · <tipo>` (tipo ∈
  `entrega|decisao|ingestao|revisao|nota`) + linhas `- fiz:`, `- decidi:`, `- pendente:`, `- fonte:`. Só acréscimo:
  o validador compara com o git (`git show HEAD:<arquivo>`) e acusa linha antiga alterada ou apagada.
- **Decisão:** `decisoes/AAAA-MM-DD-slug.md`, frontmatter `tipo: decisao` (+ `substitui: [[outra]]` opcional), seções
  `## Contexto`, `## Decisão`, `## Consequências`, `## Alternativas`. Decisão antiga nunca é editada.
- **Referência:** frontmatter `tipo: referencia` + `fonte:` (URL ou caminho em ../Dados/), seção `## Por que importa`.
- **Projeto (status sem Notion na v1):** nota `tipo: projeto` aceita (não exige) `proxima_acao:` (texto),
  `revisado:` (AAAA-MM-DD) e `repo:` (caminho em ../Projetos/, a volta da ponte); modelo em `_sistema/modelos/projeto.md`.
- O `validar` dá **aviso** (não erro) para projeto `status: ativo` sem `proxima_acao` ou com `revisado` há mais de 14 dias.
- **Segredo:** o validador barra padrões de chave/token (sk-, ghp_, AKIA, eyJ…JWT, xox, "senha:", "password=")
  e CPF formatado em qualquer .md.
- **Repo dentro do cérebro** (pasta com `.git`, pasta ou arquivo, abaixo da raiz) = erro `repo-dentro`; o conteúdo
  dele não é lido como nota. **Arquivo acima de 5 MB** = aviso `arquivo-pesado` (vai para ../Dados/ ou a nuvem).

## sistema/brain.py (núcleo, CLI + módulo; Python 3.9, só stdlib)
Acha o cérebro por: `--cerebro <caminho>` > variável `SEGUNDO_CEREBRO` > `~/.segundo-cerebro.json` (`{"cerebro": "..."}`)
> subindo do diretório atual até achar `_sistema/brain.py`. Subcomandos (saída JSON quando `--json`):
- `onde` → caminho do cérebro.
- `log --assunto X --tipo entrega --fiz "..." [--decidi ...] [--pendente ...] [--fonte ...]` → acrescenta entrada no
  mês corrente (cria o arquivo com frontmatter se não existir), valida antes de gravar; `--simular` não grava.
- `decisao --titulo "..." --contexto ... --decisao ... --consequencias ... --alternativas ... [--substitui slug]`
  → cria o arquivo pelo modelo e escreve a entrada `decisao` no log.
- `referencia --titulo ... --fonte ... --por-que ... [--resumo ...]` → cria em referencias/ + entrada `ingestao`.
- `memoria --titulo ... --texto ...` → cria/acrescenta em memoria/.
- `mapa` → regenera MAPA.md (uma linha por nota: [[nome]] · pasta · descrição = 1º parágrafo ou `descricao:`).
- `validar [--rapido]` → frontmatter, wikilinks, formato do log, só-acréscimo, segredos, repo e arquivo pesado
  dentro; código de saída 1 se erro.
- `buscar <termos>` → arquivo:linha das ocorrências (usado pelo /ask).
- `commit [--push]` → `git add` SÓ de pastas do cérebro (nunca -A), commit com mensagem curta, push opcional.
Nunca falhar em silêncio: erro sai em stderr com mensagem em português.

## sistema/instalar.py
Interativo por padrão; `--sim` (sem perguntas) com `--destino`, `--empresas N`, `--nome-empresa`, `--sem-skills`,
`--sem-sincronia`, `--home` (para testes). Passos: checa Python/git/claude (avisa, não falha, se claude faltar) →
copia template/ para o destino (recusa sobrescrever pasta não vazia) → cria Projetos/, Dados/ e Privado/ ao lado,
cada uma com LEIAME.md (não toca na que já existe) → copia
sistema/brain.py para `<cerebro>/_sistema/` → copia skills/ para `<home>/.claude/skills/<nome>/` (backup se já existir)
→ grava `<home>/.segundo-cerebro.json` → `git init` + primeiro commit → opcional: agenda a sincronia (launchd no Mac,
`schtasks` no Windows, cron no Linux; só imprime o comando se `--sim` sem `--agendar`) → imprime próximos passos.

## sistema/sincronizar.py
`git pull --rebase` + commit de log/ e memoria/ + push, nunca força, só na branch principal, sai quieto sem remoto.

## As 6 skills (skills/<nome>/SKILL.md; frontmatter `name` + `description` bilíngue com gatilhos PT e EN)
| nome | faz | chama |
|---|---|---|
| close | fecha uma entrega: entrada `entrega` no log (fiz/decidi/pendente), oferece /decide para decisão sem registro | brain.py log |
| decide | registra decisão com o porquê | brain.py decisao |
| ingest | guarda fonte de fora: original em ../Dados/<assunto>/ + nota em referencias/ com "Por que importa" | brain.py referencia |
| ask | responde só com o que está no cérebro, citando arquivo:linha; sem prova, "não achei" | brain.py buscar |
| remember | guarda pra sempre: preferência no eu.md (mostra o diff), fato em memoria/ | brain.py memoria |
| review-brain | faxina: roda validar, aponta órfãs, links quebrados, propostas velhas; não edita nota sem OK | brain.py validar/mapa |
Toda skill acha o brain.py com `python3 "$(python3 -c ...)"`? NÃO: usa `python3 <cerebro>/_sistema/brain.py` onde
`<cerebro>` vem de `~/.segundo-cerebro.json`; no Windows `python` no lugar de `python3`. Cada SKILL.md diz isso.

## Testes (testes/, unittest, sem rede)
brain.py: cada subcomando em cérebro temporário (copiado de template/), validação acusa cada tipo de erro, só-acréscimo
com git real, segredo barrado. instalar.py: `--sim --home <tmp>` ponta a ponta (cérebro criado, skills copiadas,
config gravada, git com 1 commit, validar passa, Projetos/ ao lado sem CLAUDE.md, COMECE-AQUI no commit).
exemplo/: `brain.py validar` passa com zero erro. template/: guia de bolso com as 6 skills e as 5 seções.

## prompts/ (o "primeiro dia": do histórico do chat web à primeira estrutura)
Pedidos para colar no Claude Code aberto no cérebro. **Concebidos com a skill `prompt-master`** (invocar a skill e
seguir o método dela em cada prompt). Cada arquivo: para que serve, pré-requisitos (o que baixar, onde pôr), o
prompt em bloco de código, o que esperar como saída e como conferir. Sem nada do Ali.
1. `01-exportar-historico.md` — como baixar o export do ChatGPT (Configurações → Controles de dados → Exportar) e do
   claude.ai (Settings → Privacy → Export data), e copiar a página de Memória do ChatGPT; tudo vai para `../Dados/exports/`.
2. `02-primeira-estrutura.md` — **o principal**: lê os exports (conversations.json) sem copiar bruto, entrevista a
   pessoa (≤ 5 perguntas), propõe a árvore de `empresa/` (clientes, produtos, processos, projetos) com os temas que
   mais aparecem e a contagem de conversas, espera o OK, cria as notas com frontmatter e citação da data de origem,
   escreve o `eu.md` (≤ 80 linhas, mostra antes de salvar), filtra dado pessoal/saúde/cliente, roda `brain.py validar`
   e `mapa`, registra no log. Precisa lidar com export grande (ler em partes, por tema).
3. `03-decisoes-do-historico.md` — garimpa decisões com porquê nas conversas e propõe uma por arquivo em decisoes/
   (status: proposta até a pessoa aceitar).
4. `04-google-drive.md` — pelo conector do Drive: lista a pasta da empresa, a pessoa escolhe 5–10 "regras da casa",
   vira nota em empresa/; nunca cria, edita ou apaga no Drive.
5. `05-erp-mapa-de-dados.md` — usuário só leitura, credencial fora do cérebro, produto = empresa/modelo-de-dados.md,
   sem exportar dado; dado pessoal de cliente nunca entra (LGPD).
6. `06-revisao-semanal.md` — lê o log da semana e as decisões, aponta o que esfriou, roda o validar.
7. `07-teste-de-retomada.md` — as 10 perguntas (o que é e para quem; em que pé está; próxima decisão; o que travou
   por último; 3 decisões com porquê; o que quebra se ninguém lembrar; pessoas; custo e receita; onde está cada
   coisa; o que foi descartado). Três conversas: gabarito escrito das fontes primárias e do dono, numa sessão em
   ../Dados/ que não lê o cérebro (senão o cérebro confere a si mesmo); prova numa sessão nova que só lê o
   cérebro e cita arquivo:linha; correção pelo sentido. Meta 9/10; cada lacuna vira `- pendente:` no log.
8. `08-marca-e-conteudo.md` — monta empresa/marketing/ (marcas/, personas/, formatos/, aprendizados.md,
   criativos.md) por entrevista (≤ 5 perguntas) e lista aprovada; o pesado e as referências caçadas na internet
   ficam no Drive, salvos como arquivo (não só o link), e o cérebro guarda só o índice; nunca escreve no Drive.
