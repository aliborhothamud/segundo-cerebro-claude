# 6. GitHub e outras IAs

O GitHub faz três coisas pelo cérebro:

1. **Guarda cada versão** fora do seu computador. Perdeu o notebook, o cérebro está lá.
2. **Leva o cérebro para outra máquina** (o computador do escritório e o de casa).
3. **Deixa o claude.ai e o ChatGPT lerem o mesmo cérebro**, pelo conector do GitHub de cada um.

O repositório é **privado**. Só você (e quem você convidar) vê.

## 1. Criar o repositório privado

1. Entre em github.com, clique no **+** no canto superior direito e em **New repository**.
2. **Repository name:** `meu-cerebro`.
3. Marque **Private**.
4. Não marque nada em "Add a README", ".gitignore" ou "license". O repositório precisa nascer vazio: o
   cérebro já tem o primeiro commit.
5. Clique em **Create repository**.

A página seguinte mostra o endereço do repositório, algo como `https://github.com/seu-usuario/meu-cerebro.git`.
Copie.

## 2. Deixar o seu computador entrar no GitHub

O GitHub não aceita a sua senha no terminal. É preciso um login pelo navegador, uma vez por computador.

**Windows:** o Git for Windows já traz o Git Credential Manager. No primeiro envio (passo 3), abre uma janela do
navegador pedindo para autorizar. Autorize e pronto.

**Mac:** instale o GitHub CLI (o instalador fica em cli.github.com) e rode:

```bash
gh auth login
```

Responda: `GitHub.com` → `HTTPS` → `Yes` (autenticar o git com as suas credenciais) → `Login with a web
browser`. Ele mostra um código de 8 letras, abre o navegador, você cola o código e autoriza.

## 3. O primeiro envio

Dentro do cérebro, troque o endereço pelo seu:

```bash
cd ~/cerebro/meu-cerebro
git remote add origin https://github.com/seu-usuario/meu-cerebro.git
git push -u origin main
```

O fim da saída diz:

```
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

Recarregue a página do repositório no GitHub: as pastas do cérebro estão lá, com o selo **Private** ao lado do
nome. `Dados/` e `Privado/` não estão, e não devem estar: elas ficam fora do cérebro.

## 4. Manter o GitHub em dia

Duas formas, que se completam.

**A cada entrega, pelo `brain.py`:**

```bash
python3 _sistema/brain.py commit -m "o que mudou" --push
```

Ele grava só as pastas do cérebro, recusa se o validador acusar erro e envia ao GitHub. As skills fazem o commit
(sem `--push`) quando você usa git; envie quando quiser.

**Sozinho, a cada 30 minutos, pelo `sincronizar.py`:**

```bash
python3 _sistema/sincronizar.py
```

Ele faz, nesta ordem:

1. commita o que mudou em `log/` e `memoria/` (depois de barrar segredo e conferir que o log só cresceu);
2. traz o que mudou no GitHub (`git pull --rebase`), por exemplo o que você registrou em outra máquina;
3. envia (`git push`), **nunca forçado**.

A saída:

```
sincronizar: ok (commit 9663ce3, puxado e enviado).
```

ou, sem nada novo:

```
sincronizar: ok (sem commit novo, puxado e enviado).
```

Ele só roda na branch principal. Se houver conflito, segredo ou envio recusado, ele para e explica em português,
sem estragar nada. Sem GitHub ligado, sai quieto.

O `sincronizar.py` só commita `log/` e `memoria/`, as pastas que as skills mudam o tempo todo. Notas de
`empresa/`, `decisoes/` e `referencias/` entram pelo `brain.py commit`, porque é ali que você confere antes.

Para rodar a cada 30 minutos sem pensar nisso, agende: o comando está no
[capítulo 2](02-instalar.md#agendar-a-sincronia-depois-do-capítulo-6).

### Uma segunda máquina

Na outra máquina, com git, Python e Claude Code instalados:

```bash
mkdir -p ~/cerebro && cd ~/cerebro
git clone https://github.com/seu-usuario/meu-cerebro.git
```

Depois, dois ajustes que o `git clone` não traz:

1. Crie o arquivo `.segundo-cerebro.json` na pasta pessoal, com o caminho do cérebro nesta máquina:
   `{"cerebro": "/Users/voce/cerebro/meu-cerebro"}` (no Windows, `{"cerebro": "C:\\Users\\voce\\cerebro\\meu-cerebro"}`).
2. Copie as seis pastas de `skills/` do kit para `.claude/skills/` na pasta pessoal.

`Dados/` e `Privado/` não viajam pelo GitHub, por desenho. Se precisar delas na outra máquina, copie por um meio
seu (pen drive, disco na nuvem da empresa).

## 5. claude.ai e ChatGPT lendo o mesmo cérebro

**A regra: uma fonte da verdade.** O cérebro mora na pasta e no GitHub. O claude.ai e o ChatGPT **leem**. Não
copie notas para dentro deles, não mantenha um segundo cérebro lá, e não edite o repositório por eles. O que
surgir de bom numa conversa no celular, traga para o Claude Code e registre com `/remember`, `/decide` ou
`/ingest`. Assim o validador confere tudo, e não existem duas versões do mesmo fato.

Ao ligar o conector, dê acesso **só** ao repositório `meu-cerebro`, não a todos os seus repositórios.

> Caminhos conferidos em **10/11/2026**. O do claude.ai, na documentação oficial da Anthropic. O do ChatGPT, num
> guia de terceiros atualizado em 01/11/2026, porque a central de ajuda da OpenAI bloqueou a leitura
> automática no dia da conferência. Menus mudam de nome: se não achar, procure "GitHub" dentro das
> Configurações.

### claude.ai

**Ligar a conta do GitHub (uma vez):**

1. Em claude.ai, vá em **Customize → Connectors** (claude.ai/customize/connectors).
2. Clique em **GitHub Integration** e depois em **Connect**.
3. Autorize no GitHub. Para repositório privado, o Claude mostra "Claude cannot access that resource" e um
   link **here**: ele abre a página do app do Claude no GitHub, onde você escolhe **Only select repositories**
   e marca `meu-cerebro`.

Funciona em todos os planos, inclusive o gratuito. Nos planos Team e Enterprise, alguém da administração precisa
ligar o GitHub para a organização antes.

**Numa conversa:** clique no **+** embaixo, à esquerda da caixa de mensagem → **Add from GitHub** → escolha
`meu-cerebro` → **Add repository** → envie a pergunta.

**Num projeto (melhor para uso frequente):** crie um projeto **privado** (projeto compartilhado não aceita
GitHub), chamado por exemplo "Meu cérebro". Na área de conhecimento do projeto, **+** → **GitHub** → escolha
`meu-cerebro` → marque as pastas (`MAPA.md`, `eu.md`, `empresa/`, `decisoes/`, `memoria/`, `referencias/`) →
**Add files**.

O projeto **não atualiza sozinho**. Depois de mudanças no cérebro, clique em **Sync now** no repositório, dentro
do conhecimento do projeto. O claude.ai lê o nome e o conteúdo dos arquivos; não vê o histórico de commits.

Cole nas instruções do projeto:

```text
Você responde com base nos arquivos do repositório meu-cerebro. Comece pelo MAPA.md para achar as notas.
Cite o arquivo de onde tirou cada afirmação. Se não estiver nos arquivos, diga "não achei no cérebro".
Não proponha editar o repositório: mudanças eu faço pelo Claude Code.
```

### ChatGPT

**Ligar a conta do GitHub (uma vez):**

1. Em chatgpt.com, abra **Configurações → Plugins** (em contas mais antigas o menu se chamava **Apps** ou
   **Conectores**) e escolha **GitHub**.
2. Entre na conta do GitHub e autorize.
3. Instale o app **ChatGPT Codex Connector** na sua conta do GitHub e escolha **Only select repositories** →
   `meu-cerebro`. Sem essa etapa, o ChatGPT não vê repositório privado nenhum.
4. Espere uns 5 minutos para o repositório aparecer.

Para trocar os repositórios depois: **Configurações → Plugins → GitHub**.

A OpenAI descreve o app do GitHub no ChatGPT como **só leitura**: ele lê e busca no repositório, não cria nem
altera nada. A disponibilidade varia por plano: em algumas contas ele aparece só na pesquisa aprofundada (*deep
research*) ou no modo agente. Em espaços Business, Enterprise e Edu, a administração precisa liberar o GitHub
antes.

**Numa conversa:** peça citando o repositório, por exemplo:

```text
No repositório meu-cerebro do GitHub, leia o MAPA.md e me diga o que está decidido sobre frete.
Cite o arquivo de cada afirmação.
```

### O que esperar das outras IAs

- Elas leem a versão que está no GitHub, não a do seu computador. Mudou algo agora? Envie
  (`brain.py commit --push` ou espere a sincronia) e, no projeto do claude.ai, clique em **Sync now**.
- Elas não rodam o `brain.py`. A busca e a citação de `arquivo:linha` são mais precisas no Claude Code, com o
  `/ask`.
- `Dados/` e `Privado/` nunca chegam a elas, porque nunca vão para o GitHub.
