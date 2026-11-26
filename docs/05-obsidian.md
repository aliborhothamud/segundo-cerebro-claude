# 5. Obsidian: a janela de leitura

O Obsidian é um app grátis que lê uma pasta de markdown e mostra as notas formatadas, com os links clicáveis e um
grafo das ligações. No método, ele é **a janela**: você lê por ele. Quem escreve é o Claude Code.

O cérebro não depende do Obsidian. Se um dia você trocar de app, a pasta continua igual e o Claude continua
lendo.

## Abrir o cérebro como cofre

O Obsidian chama cada pasta aberta de **cofre** (*vault*).

1. Abra o Obsidian.
2. Na tela inicial, clique em **Abrir pasta como cofre** (*Open folder as vault*).
3. Escolha a pasta `meu-cerebro` (não a pasta pai, nem `Dados/` ou `Privado/`).
4. Se ele perguntar se confia no autor do cofre, clique em **Confiar**. O cofre do kit não traz plugin nenhum;
   a pasta `.obsidian/` só tem dois arquivos de configuração.

Você vê à esquerda: `decisoes`, `empresa`, `log`, `memoria`, `referencias`, `CLAUDE.md`, `eu.md` e `MAPA.md`. A
pasta `_sistema/` não aparece: o kit esconde de propósito (filtro em `.obsidian/app.json`), porque lá só tem o
programa e os modelos.

## Ler as notas

- Clique em `MAPA.md`: é o índice de tudo, uma linha por nota. Cada `[[nome]]` é clicável.
- Clique em `empresa/empresa.md`: a nota-porta da empresa leva a clientes, produtos, processos e projetos.
- **Ctrl + O** (no Mac, **Cmd + O**) abre qualquer nota pelo nome.
- **Ctrl + Shift + F** (no Mac, **Cmd + Shift + F**) procura um texto em todas as notas.

## Wikilinks

As notas se ligam por `[[nome-do-arquivo]]`, sem o `.md` e sem a pasta. `[[distribuidora-bola-forte]]` abre
`empresa/clientes/distribuidora-bola-forte.md`. Com outro texto à mostra: `[[distribuidora-bola-forte|o
fornecedor]]`.

- O nome do arquivo é o endereço da nota. Renomear a nota pelo Obsidian atualiza os links (o kit liga essa
  opção). Renomear pelo Finder ou pelo Explorer quebra os links, e o validador acusa.
- Link para nota que não existe aparece apagado no Obsidian e vira `ERRO [wikilink]` no validador.
- Na barra lateral direita, **Links de entrada** (*Backlinks*) mostra quem aponta para a nota aberta. É assim
  que você descobre, por exemplo, todas as decisões que citam um cliente.

## O grafo

O grafo desenha cada nota como um ponto e cada link como uma linha. Abra pelo ícone de grafo na barra da
esquerda, ou pela paleta de comandos (**Ctrl + P** / **Cmd + P**, digite "grafo" ou "graph").

### Tire o MAPA do grafo

O `MAPA.md` liga para **todas** as notas. No grafo, ele vira um sol no meio, com uma linha para cada ponto, e
esconde as ligações que importam. Por isso o grafo do kit já vem com um filtro:

```
-file:MAPA
```

Ele está no campo de busca do grafo (ícone de engrenagem no canto do grafo, seção **Filtros**). O sinal de menos quer dizer "sem".
Com o filtro, sobram as conexões de verdade: o projeto que liga a decisão, a decisão que cita o cliente, a
memória que explica o processo.

Se você abriu o grafo e viu o sol:

1. No canto superior direito do grafo, clique na engrenagem e abra a seção **Filtros**.
2. No campo de busca, escreva `-file:MAPA`.

O filtro esconde qualquer nota com "mapa" no nome. Se você criar uma nota chamada, por exemplo,
`mapa-de-concorrentes`, troque o filtro por `-path:MAPA.md`.

Para tirar também o log do grafo (ele liga para muita coisa no fim do mês): `-file:MAPA -path:log/`.

### Como ler o grafo

- **Ponto solto, sem linha:** nota órfã. Ninguém aponta para ela, e ela tende a ser esquecida. O `/review-brain`
  sugere em qual nota-porta ela entra.
- **Ponto com muitas linhas:** um assunto central (o cliente que mais aparece, o projeto em andamento).
- **Grupos separados:** assuntos que não conversam. Às vezes é normal; às vezes falta um link.

## O que não fazer

- **Não ponha repositório de código dentro do cofre.** Uma pasta de programa traz milhares de arquivos (como
  `node_modules/`). O Obsidian fica lento, a busca enche de lixo e o grafo vira ruído. Código mora em `Projetos/`,
  ao lado do cérebro (capítulo 1), e o validador acusa repositório dentro dele.
- **Não ponha pastas enormes dentro do cofre.** Export do ChatGPT, backup de fotos, planilhas do sistema: tudo
  isso vai para `Dados/`, ao lado do cérebro. O cérebro guarda o destilado.
- **Não abra a pasta pai como cofre.** Abrindo a pasta que contém `meu-cerebro/`, `Projetos/`, `Dados/`
  e `Privado/`, o Obsidian indexa o código, o bruto e o sensível junto.
- **Não edite o `MAPA.md` nem o `log/` pelo Obsidian.** O mapa é gerado pelo `brain.py mapa`. O log só cresce
  pelas skills. Se você mudar uma linha antiga do log, o validador acusa.
- **Não instale plugin que reescreve arquivos em massa** (formatadores automáticos, renomeadores) sem testar
  numa cópia. Eles mudam frontmatter e links fora do formato que o validador cobra.
- **Leia à vontade, escreva pouco.** Pode corrigir uma frase numa nota pelo Obsidian. Mudanças grandes, peça ao
  Claude: ele segue os modelos e roda o validador.

## O que o kit configura em `.obsidian/`

| Arquivo | O que faz |
|---|---|
| `app.json` | Esconde `_sistema/` e `node_modules/`; usa wikilink (não link markdown); atualiza links ao renomear |
| `graph.json` | O grafo abre com o filtro `-file:MAPA` |

O estado da janela (abas abertas, painéis) fica em `.obsidian/workspace.json`, que o `.gitignore` do cérebro
deixa fora do git: ele muda a cada clique.
