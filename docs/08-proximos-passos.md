# 8. Próximos passos

A v1 é o núcleo: a pasta, o git, o Claude Code, o Obsidian, o validador e as 6 skills. A v1.1 trouxe o guia de
bolso (`COMECE-AQUI.md`), a pasta `Projetos/` ao lado do cérebro, o teste de retomada (prompt 07) e o módulo de
marca e conteúdo (prompt 08). Ainda faltam as tarefas no Notion; depois vêm as travas (v2) e, mais à frente, a camada de
Operações. Equipe e sócios ficam de fora por enquanto.

## Tarefas no Notion (módulo opcional previsto para a v1.1, ainda não feito)

O cérebro guarda o que dura: quem é o cliente, como o processo funciona, por que se decidiu algo. Tarefa do dia
a dia muda toda hora e não cabe ali. Na v1, cada projeto tem uma só `proxima_acao`, e as pendências moram no
log.

O módulo liga um gerenciador de tarefas, o **Notion**, para quem precisa de lista de tarefas de verdade:

- **No Notion:** a tarefa, o prazo, o status, o "o que eu faço hoje".
- **No cérebro:** o resto. A decisão que gerou a tarefa continua em `decisoes/`; a entrega continua no `log/`.
- **A ponte (o plano, ainda não feito):** ao fechar uma entrega, o `/close` também marca a tarefa como feita no
  Notion.

Quem não usa Notion continua com a `proxima_acao` dos projetos.

## Equipe e sócios: fora da v1

Um cérebro com mais de uma pessoa escrevendo levanta perguntas que a v1 não responde: quem aprova a decisão, quem
vê o salário, o que acontece quando dois registram a mesma entrega. Há três desenhos possíveis:

| Desenho | Como funciona | Bom para | O problema |
|---|---|---|---|
| **Repositório único** | Todos escrevem no mesmo cérebro, no mesmo repositório do GitHub. | Sócios que decidem juntos e confiam um no outro. | Conflito quando dois mexem no mesmo arquivo ao mesmo tempo. O `eu.md` deixa de ser de alguém. Tudo o que um vê, todos veem. |
| **Cérebros separados** | Cada pessoa tem o seu cérebro e o seu repositório. Ninguém escreve no do outro. | Pessoas com assuntos diferentes (um no comercial, outro no financeiro). | O fato da empresa se repete nos dois e começa a divergir. Fere o princípio "cada fato num lugar só". |
| **Híbrido** | Um cérebro da empresa, compartilhado (clientes, processos, decisões), e um cérebro pessoal de cada um (o `eu.md`, a memória, o que é sensível). | O caso mais comum de empresa pequena com sócios. | Precisa de regra clara de onde cada coisa mora e de permissão por repositório. É o mais trabalhoso de montar. |

**Por que fica fora da v1:** cada desenho pede travas que a v1 ainda não tem. Quem pode aceitar uma proposta de
decisão? Como impedir que um sócio veja o `Privado/` do outro? Como resolver dois registros simultâneos no log sem
apagar nenhum? Sem essas respostas em código, o cérebro compartilhado acumula fato repetido e decisão sem dono. Até lá, o caminho seguro é um cérebro por pessoa, e decisão da empresa registrada por quem decidiu.

## v2 · Travas e sincronia robusta

O princípio 3 diz que regra que não pode falhar vira código. Na v1, o código é o validador: ele confere **depois**
e recusa o commit com erro. Na v2, as regras viram **travas** que impedem o erro **antes**:

- **Hooks do Claude Code.** Um hook roda sozinho em certos momentos (antes de gravar um arquivo, por exemplo). Com
  ele, o Claude fica impedido de alterar uma linha antiga do log ou de escrever um segredo, em vez de só ser
  acusado depois.
- **Sincronia robusta.** Hoje o `sincronizar.py` para e avisa quando há conflito, sem resolver. O plano para a v2
  é resolver os casos simples sozinha (duas entradas novas no mesmo log, em máquinas diferentes, viram as duas, na ordem) e
  avisar só do que precisa de você.

## Depois da v2 · A camada de Operações (só a ideia)

Até aqui, quem escreve no cérebro é você conversando com o Claude. O próximo degrau é ter **agentes trabalhando
sozinhos**, em rotina: um que monta a pauta de conteúdo toda semana, outro que edita o vídeo, outro que confere
antes de publicar. Esse trabalho não cabe no cérebro (gera arquivo pesado, rascunho, estado de cada peça) e nem em
`Projetos/` (não é código de produto). Ele pede uma terceira pasta ao lado:

```
cerebro/
├── meu-cerebro/    conhecimento: você pensa e decide aqui
├── Projetos/       código: você programa aqui
├── Operacoes/      onde os agentes trabalham, uma pasta por operação
├── Dados/          o bruto
└── Privado/        o sensível
```

Três regras desenham a camada, e nenhuma está construída no kit:

- **Cada agente é dono de pastas declaradas.** O de pauta escreve só em `pautas/`, o de edição só em `obras/`.
  Quem faz não revisa: a revisão é de outro agente ou sua.
- **Travas antes de agir.** Piloto, rotina e publicação são três aprovações separadas suas. Nada sai para a rua
  sem o seu OK, e gasto novo (uma ferramenta paga, uma voz sintética) também não.
- **Nenhum agente escreve no cérebro direto.** O que vira conhecimento (o formato que funcionou, a lição de um
  post que deu errado) entra como **proposta** numa pasta `para-o-cerebro/` da operação, e uma conversa sua com o
  Claude ingere, com o mesmo cuidado de qualquer fonte de fora. O cérebro continua sendo escrito com o seu OK.

Por que fica para depois: cada regra acima precisa de trava em código (o hook da v2), senão vira pedido que o
agente segue "quase sempre". E vale começar pelo módulo de marca e conteúdo (prompt 08): a ficha de marca é a
regra que os agentes de uma operação de conteúdo vão ler.

## Como contribuir

O kit é aberto: código em MIT, texto em CC BY 4.0. Contribuições que ajudam mais:

- **Relato de uso.** Instalou? Travou em algum passo? Abra uma *issue* no GitHub dizendo o sistema (Mac ou
  Windows), o passo e a mensagem que apareceu.
- **Correção de caminho de menu.** Os menus do ChatGPT, do claude.ai e do Obsidian mudam. Se um caminho deste
  tutorial não bate mais, mande a correção com a data em que você conferiu.
- **Código.** Antes de abrir um *pull request*, rode os testes:

  ```bash
  python3 -m unittest discover -s testes
  ```

  Eles rodam também no GitHub, no Mac, no Windows e no Linux, a cada mudança.
- **Prompts novos** para `prompts/`, no mesmo formato dos existentes: para que serve, pré-requisitos, o prompt, o
  que esperar e como conferir.

Criado por **Ali Hamud · Montaha Labs**.
