# 06 · Revisão semanal

## Para que serve

Um cérebro em que você não confia vira gaveta. A revisão semanal é o que mantém a confiança: uma vez por semana,
em 20 a 30 minutos, o Claude Code lê o que aconteceu (o log), o que ficou pendurado (pendências e decisões em
proposta) e o estado de cada projeto, e te pergunta só o que precisa de você: qual é a próxima ação de cada projeto
parado e o que sai de cena. No fim, confere o cérebro com o validador e registra a revisão no log.

O método tem três etapas: **limpar** (fechar o que ficou solto), **atualizar** (cada projeto com próxima ação) e
**decidir o foco** (o que importa na semana que vem). A revisão só termina quando todos os passos obrigatórios
foram feitos ou pulados com motivo: o próprio prompt mostra essa lista no fim.

Tudo fica onde já mora: no `log/`, em `decisoes/` e nas notas de projeto. Nada de lista nova.

## Pré-requisitos

- O cérebro com pelo menos uma semana de uso (entradas no `log/`).
- Notas de projeto com os campos `proxima_acao:` e `revisado:` no frontmatter. Se ainda não têm, o prompt pergunta
  e preenche.
- Sessão nova do Claude Code na pasta `meu-cerebro`. Um horário fixo ajuda: sexta à tarde ou segunda cedo.

## O prompt

```text
## Objetivo
Fazer a revisão semanal deste cérebro: limpar o que ficou solto, deixar cada projeto ativo com uma próxima ação e
uma data de revisão, apontar o que esfriou e registrar tudo no log. Use as evidências do cérebro antes de me
perguntar qualquer coisa: minha memória é justamente o que não é confiável.

## Regras
- Fonte de tudo: log/ (os dois arquivos mais recentes, se a semana pegar a virada do mês), decisoes/ e as notas de
  projeto (tipo: projeto). Leia MAPA.md primeiro para achar os arquivos.
- Não edite nota nenhuma sem meu OK. As únicas mudanças permitidas, sempre depois do meu OK: os campos
  proxima_acao, revisado e status das notas de projeto; o campo status das decisões em proposta (para ativo ou
  arquivado). Nunca reescreva o texto de uma decisão.
- NUNCA altere nem apague linha antiga do log. O log só recebe a entrada nova, pelo comando.
- Não crie listas, pastas ou arquivos novos.
- Pergunte uma coisa por vez e sugira a resposta quando der ("sugestão: ligar para o fornecedor X; serve?").
- Teto de 30 minutos de conversa: se passar, feche o que deu, marque o resto como pulado com motivo e siga para o
  registro.

## Etapa 1 · Limpar
1. Semana: resuma as entradas do log dos últimos 7 dias em até 8 linhas, agrupadas por assunto: o que foi
   entregue, decidido e ingerido.
2. Pendências: liste as linhas "- pendente:" das últimas 4 semanas que nenhuma entrada posterior resolveu. Para
   cada uma, eu escolho: vira próxima ação de um projeto, continua pendente ou cai (registre como descartada).
3. Propostas: liste as decisões com status: proposta criadas há mais de 7 dias. Para cada uma, eu escolho: aceitar
   (status: ativo), recusar (status: arquivado) ou esperar mais uma semana.

## Etapa 2 · Atualizar
4. Projetos: para cada nota com tipo: projeto e status: ativo, mostre numa tabela: projeto · proxima_acao ·
   revisado · última menção no log. Marque os que estão sem próxima ação, com revisado há mais de 14 dias ou sem
   menção no log há mais de 14 dias. Para cada marcado, me pergunte a próxima ação (uma linha, concreta, começando
   por verbo) e, com meu OK, atualize proxima_acao e ponha revisado: <hoje>. Nos que não estão marcados, só
   atualize revisado depois que eu confirmar que a próxima ação continua valendo.
5. O que esfriou: aponte projetos e notas de empresa/ sem menção no log há mais de 30 dias. Para cada um, eu
   escolho: segue ativo (e ganha próxima ação), pausa (status: arquivado) ou fica como está.
6. Validar: rode python3 _sistema/brain.py validar (no Windows: python). Erro: corrija com meu OK até zero.
   Aviso: liste e diga quais o passo 4 já resolveu.

## Etapa 3 · Decidir o foco
7. Foco da semana: com base no que apareceu, sugira de 1 a 3 projetos para a semana que vem, com a próxima ação de
   cada um. Eu confirmo ou troco.
8. Registro: se alguma nota foi criada, renomeada ou arquivada, rode python3 _sistema/brain.py mapa. Depois:
   python3 _sistema/brain.py log --assunto revisao-semanal --tipo revisao --fiz "<pendências fechadas, propostas aceitas, projetos atualizados>" --decidi "foco da semana: <projetos>" --pendente "<o que foi pulado ou continua aberto>"

## Encerramento (obrigatório)
Mostre a lista dos passos 1 a 8, cada um como FEITO, PULADO (com o motivo) ou FALTANDO. A revisão só está
COMPLETA se nenhum passo estiver FALTANDO e se os passos 4, 6 e 8 estiverem FEITOS (esses não podem ser pulados).
Diga COMPLETA ou INCOMPLETA, sem suavizar. Se INCOMPLETA, diga o que falta e pare.
Termine com uma linha: a primeira ação de segunda-feira.
Não faça commit.

## Progresso
Ao fim de cada etapa: ✅ Etapa N — <o que mudou> — <arquivos>.
```

## O que esperar

- Um resumo curto da semana, tirado do log.
- Algumas perguntas rápidas, uma por vez: o que fazer com cada pendência velha, cada decisão em proposta e cada
  projeto parado.
- A tabela de projetos com o que está sem próxima ação ou parado há mais de 14 dias.
- O validador rodado, uma entrada `revisao` no log e a lista final com **COMPLETA** ou **INCOMPLETA**.

## Como conferir

- A lista final diz **COMPLETA**. Se disse INCOMPLETA, o que falta está nomeado: resolva ou rode de novo na
  semana que vem com menos itens.
- Abra uma nota de projeto: `proxima_acao` é uma ação concreta e `revisado` tem a data de hoje.
- `python3 _sistema/brain.py validar`: zero erro e, idealmente, zero aviso de projeto parado.
- Grave: `python3 _sistema/brain.py commit`.
- Se você instalou as skills, `/review-brain` faz a faxina mais pesada (notas órfãs, links quebrados) quando o
  validador começar a acumular avisos.
