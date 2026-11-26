# 2. Instalar

Tempo: 15 a 30 minutos, quase tudo em checar os pré-requisitos. O instalador em si leva menos de um minuto.

O mesmo instalador (`sistema/instalar.py`) roda no Mac e no Windows. O que muda é o terminal e o nome do
Python: no Mac é `python3`; no Windows, `python`.

---

## Mac

### 1. Pré-requisitos

Abra o **Terminal** (Cmd + Espaço, digite "Terminal", Enter) e rode cada linha. Ao lado, o que você deve ver.

| O quê | Comando | Deu certo se aparece |
|---|---|---|
| git | `git --version` | `git version 2.` alguma coisa |
| Python 3.9+ | `python3 --version` | `Python 3.9` ou maior (3.10, 3.12…) |
| Claude Code | `claude --version` | um número de versão |
| Obsidian | abra o app | a tela inicial do Obsidian |
| GitHub | entre em github.com | a sua conta logada |

Se faltar algo:

- **git ou Python:** num Mac novo, o `git --version` abre uma janela oferecendo as "ferramentas de linha de
  comando". Clique em **Instalar**. Elas trazem o git e o Python 3 juntos. Depois rode as duas linhas de novo.
- **Claude Code:** instale pelo site da Anthropic (claude.com/claude-code). Rode `claude` uma vez e faça o
  login quando ele pedir.
- **Obsidian:** baixe em obsidian.md. É grátis para uso pessoal.
- **GitHub:** crie a conta em github.com. O repositório vem no capítulo 6.

Configure o seu nome e e-mail no git, se nunca fez (o primeiro commit precisa deles):

```bash
git config --global user.name "Seu Nome"
git config --global user.email "voce@exemplo.com"
```

### 2. Baixar o kit

```bash
cd ~
git clone https://github.com/aliborhothamud/segundo-cerebro-claude.git
cd segundo-cerebro-claude
```

Sem git? Na página do kit no GitHub, botão verde **Code → Download ZIP**. Descompacte e, no Terminal, `cd` até a
pasta.

### 3. Rodar o instalador

```bash
python3 sistema/instalar.py
```

Ele confere o ambiente e faz cinco perguntas. Entre colchetes, a resposta padrão (Enter aceita):

```
== Segundo cérebro: instalação ==
ok  Python 3.9.6
ok  git em /usr/bin/git
ok  Claude Code em /usr/local/bin/claude
Onde criar o cérebro? [/Users/voce/meu-cerebro]:
Quantas empresas ele vai cobrir? [1]:
Nome da empresa 1 [Minha empresa]:
Instalar as 6 skills no Claude Code? (s/n) [s]:
Agendar a sincronia com o GitHub a cada 30 min? (só envia depois que você ligar um remoto) (s/n) [n]:
```

**Dica para a primeira pergunta.** As pastas `Projetos/`, `Dados/` e `Privado/` nascem **ao lado** do cérebro.
Com a resposta padrão, elas aparecem soltas na sua pasta pessoal. Para manter as quatro juntas, responda com uma pasta própria,
por exemplo `~/cerebro/meu-cerebro`. O resultado fica assim:

```
cerebro/
├── meu-cerebro/
├── Projetos/
├── Dados/
└── Privado/
```

**Sincronia:** responda `n` agora. Você agenda no capítulo 6, depois de ligar o GitHub.

Em seguida ele trabalha sozinho e mostra uma linha por passo:

```
ok  cérebro criado em /Users/voce/cerebro/meu-cerebro (empresa)
ok  criada /Users/voce/cerebro/Projetos (fora do cérebro e do git)
ok  criada /Users/voce/cerebro/Dados (fora do cérebro e do git)
ok  criada /Users/voce/cerebro/Privado (fora do cérebro e do git)
ok  brain.py e sincronizar.py copiados para _sistema/
ok  6 skills em /Users/voce/.claude/skills: ask, close, decide, ingest, remember, review-brain
ok  configuração em /Users/voce/.segundo-cerebro.json
ok  git iniciado na branch main, primeiro commit 78338aa
ok  brain.py validar: Resumo: 0 erro(s), 0 aviso(s) em 22 arquivo(s) .md.
--  sincronia não agendada

== Pronto. Próximos passos ==
1. Leia o COMECE-AQUI.md do cérebro (2 minutos) e abra a pasta /Users/voce/cerebro/meu-cerebro no Obsidian (Abrir pasta como cofre).
2. Abra o Claude Code nela:  cd "/Users/voce/cerebro/meu-cerebro"  e depois  claude
3. Siga o prompts/02-primeira-estrutura.md do kit para trazer o histórico dos seus chats.
4. Crie um repositório PRIVADO no GitHub e ligue:  git remote add origin <url>  e  git push -u origin main
5. Confira quando quiser:  python3 "/Users/voce/cerebro/meu-cerebro/_sistema/brain.py"  validar
```

O número do commit (`78338aa`) muda a cada instalação.

---

## Windows

### 1. Pré-requisitos

Abra o **PowerShell** (tecla Windows, digite "PowerShell", Enter) e rode cada linha.

| O quê | Comando | Deu certo se aparece |
|---|---|---|
| git | `git --version` | `git version 2.` alguma coisa |
| Python 3.9+ | `python --version` | `Python 3.9` ou maior |
| Claude Code | `claude --version` | um número de versão |
| Obsidian | abra o app | a tela inicial do Obsidian |
| GitHub | entre em github.com | a sua conta logada |

Se faltar algo:

- **git:** baixe o **Git for Windows** em git-scm.com e instale com as opções padrão. Feche e abra o PowerShell
  de novo: programa recém-instalado só aparece num terminal novo.
- **Python:** baixe em python.org. Na primeira tela do instalador, marque **Add python.exe to PATH** antes de
  clicar em Install. Feche e abra o PowerShell de novo.
- **Claude Code:** instale pelo site da Anthropic (claude.com/claude-code), rode `claude` uma vez e faça o login.
- **Obsidian:** baixe em obsidian.md.
- **GitHub:** crie a conta em github.com.

Configure o seu nome e e-mail no git:

```powershell
git config --global user.name "Seu Nome"
git config --global user.email "voce@exemplo.com"
```

### 2. Baixar o kit

```powershell
cd ~
git clone https://github.com/aliborhothamud/segundo-cerebro-claude.git
cd segundo-cerebro-claude
```

### 3. Rodar o instalador

```powershell
python sistema\instalar.py
```

As perguntas e as linhas `ok` são as mesmas do Mac, com caminhos do Windows. Na primeira pergunta, digite o
caminho inteiro de uma pasta própria, por exemplo `C:\Users\voce\cerebro\meu-cerebro`. No fim, os próximos
passos usam `python` no lugar de `python3`.

---

## Sem perguntas (`--sim`)

Para rodar sem responder nada, use `--sim` com as opções:

```bash
python3 sistema/instalar.py --sim --destino ~/cerebro/meu-cerebro --nome-empresa "Minha Loja"
```

| Opção | O que faz |
|---|---|
| `--destino PASTA` | onde criar o cérebro (padrão: `meu-cerebro` na sua pasta pessoal) |
| `--empresas N` | quantas empresas; com 2 ou mais, cria `areas/<empresa>/` no lugar de `empresa/` |
| `--nome-empresa "Nome"` | o nome da empresa; repita a opção para cada uma |
| `--sem-skills` | não copia as skills |
| `--sem-sincronia` | não agenda nem mostra o comando da sincronia |
| `--agendar` | agenda a sincronia de verdade (sem ela, o `--sim` só imprime o comando) |

`python3 sistema/instalar.py --help` mostra a lista.

## O que o instalador faz

1. Confere Python, git e Claude Code. Sem Python 3.9+ ou sem git, ele para. Sem o Claude Code, só avisa.
2. Copia o cérebro vazio (`template/`) para a pasta escolhida. **Nunca sobrescreve:** se a pasta existe e tem
   arquivo, ele para.
3. Cria `Projetos/`, `Dados/` e `Privado/` ao lado do cérebro, cada uma com um `LEIAME.md`. Se alguma já existe
   (você já tem uma pasta `Projetos/` com seus repositórios, por exemplo), ele não toca nela.
4. Copia o `brain.py` e o `sincronizar.py` para `_sistema/`.
5. Copia as 6 skills para `.claude/skills/` na sua pasta pessoal. Se já existir uma skill com o mesmo nome, a
   antiga vai para `.claude/skills-backup/<data-hora>/`.
6. Grava `.segundo-cerebro.json` na sua pasta pessoal, com o caminho do cérebro. É assim que as skills acham o
   cérebro de qualquer pasta.
7. Inicia o git na branch `main`, gera o `MAPA.md` e faz o primeiro commit.
8. Roda o validador. Se o cérebro novo não passar, a instalação para com o motivo.
9. Agenda a sincronia, se você pediu.

## Conferir que deu certo

Dentro do cérebro:

```bash
cd ~/cerebro/meu-cerebro
python3 _sistema/brain.py validar
```

Tem de terminar com `0 erro(s)`:

```
Resumo: 0 erro(s), 0 aviso(s) em 22 arquivo(s) .md.
```

Mais três conferências rápidas:

```bash
python3 _sistema/brain.py onde     # mostra o caminho do cérebro
git log --oneline                  # uma linha: "cerebro: estrutura inicial"
ls ~/.claude/skills                # ask close decide ingest remember review-brain
```

No Windows, troque `python3` por `python` e `ls ~/.claude/skills` por `dir ~\.claude\skills`.

Abra o Claude Code fora do cérebro e digite `/`: as seis skills aparecem na lista.

## Agendar a sincronia (depois do capítulo 6)

A sincronia (`sincronizar.py`) leva o log e a memória para o GitHub a cada 30 minutos e traz o que mudou em
outra máquina. Só faz sentido com o repositório do GitHub ligado. Sem ele, ela sai quieta:

```
sincronizar: sem remoto configurado; nada a fazer (ligue o GitHub para sincronizar).
```

Para agendar depois da instalação, rode na pasta do kit, trocando o caminho pelo do seu cérebro:

**Mac:**

```bash
python3 -c "import sys; sys.path.insert(0, 'sistema'); import instalar, platform; from pathlib import Path; i = instalar.comando_agendamento(platform.system(), sys.executable, Path('/Users/voce/cerebro/meu-cerebro'), Path.home()); instalar.executar_agendamento(i); print('ok', i['sistema'])"
```

**Windows (PowerShell):**

```powershell
python -c "import sys; sys.path.insert(0, 'sistema'); import instalar, platform; from pathlib import Path; i = instalar.comando_agendamento(platform.system(), sys.executable, Path(r'C:\Users\voce\cerebro\meu-cerebro'), Path.home()); instalar.executar_agendamento(i); print('ok', i['sistema'])"
```

É o mesmo código que o instalador usa quando você responde `s` na última pergunta. No Mac ele cria um agente do
launchd; no Windows, uma tarefa chamada `SegundoCerebroSincronizar` no Agendador de Tarefas.

Para desligar:

- **Mac:** `launchctl unload -w ~/Library/LaunchAgents/com.segundo-cerebro.sincronizar.plist`
- **Windows:** `schtasks /Delete /TN SegundoCerebroSincronizar /F`

No Mac, o registro de cada rodada fica em `~/Library/Logs/segundo-cerebro-sincronizar.log`.

## Problemas comuns

**Windows: `python3` não funciona, ou abre a Microsoft Store.** No Windows o comando é `python`. Se nem
`python` funciona, ou aparece "Python was not found", o Python não está no PATH. Reinstale pelo python.org
marcando **Add python.exe to PATH**. Se continuar abrindo a Store, desligue os atalhos em **Configurações →
Aplicativos → Configurações avançadas de aplicativos → Aliases de execução do aplicativo**, nas linhas
`python.exe` e `python3.exe`.

**O git não sabe quem você é.** O instalador para com:

```
instalar.py: erro: o git ainda não sabe seu nome e e-mail (precisa deles para o primeiro commit). Rode:
    git config --global user.name "Seu Nome"
    git config --global user.email "voce@exemplo.com"
e depois o instalador de novo.
```

Rode as duas linhas com os seus dados e repita o instalador.

**A pasta já existe.** O instalador nunca apaga nada:

```
instalar.py: erro: /Users/voce/meu-cerebro já existe e não está vazia. O instalador nunca sobrescreve: escolha outra pasta (--destino) ou esvazie esta.
```

Escolha outro nome na primeira pergunta.

**"não achei o Claude Code".** É só aviso: o cérebro foi criado. Instale o Claude Code e abra um terminal novo.
As skills já estão no lugar.

**Python antigo.** Abaixo do 3.9, o instalador para e diz a versão encontrada. Instale um Python novo pelo
python.org.

**`git` ou `python` "não é reconhecido" logo depois de instalar (Windows).** Feche o PowerShell e abra outro.
