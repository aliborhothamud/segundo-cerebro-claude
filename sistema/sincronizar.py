#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sincronizar.py: leva o cérebro para o GitHub e traz de volta (kit segundo-cerebro-claude).

Uso:  python3 sincronizar.py [--cerebro PASTA]      (no Windows, `python`)

O que faz, nesta ordem:
  1. commita só o que mudou em log/ e memoria/ (depois de barrar segredo e conferir o só-acréscimo);
  2. `git pull --rebase --autostash` (se houver upstream);
  3. `git push`, nunca forçado.

Regras: só roda na branch principal (main ou master); sem remoto, sai quieto (código 0) dizendo isso numa
linha; merge ou rebase pela metade, conflito, segredo ou push recusado saem com código 1 e a mensagem em
português no stderr. Branch errada ou HEAD solto: código 3 (pulou, nada feito).
Feito para rodar agendado (launchd, Agendador de Tarefas ou cron) a cada 30 minutos.
"""

import argparse
import socket
import sys
from pathlib import Path
from typing import List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brain  # noqa: E402  (mora ao lado: sistema/ no kit, _sistema/ no cérebro)

PASTAS_SINCRONIA = ("log", "memoria")
PULOU = 3


def _rotulo() -> str:
    try:
        return socket.gethostname().split(".")[0] or "esta-maquina"
    except OSError:
        return "esta-maquina"


def ramo_principal(cerebro: Path, remoto: str) -> Optional[str]:
    r = brain.git(cerebro, "symbolic-ref", "--short", "refs/remotes/%s/HEAD" % remoto)
    if r.returncode == 0 and "/" in r.stdout.strip():
        return r.stdout.strip().split("/", 1)[1]
    for nome in ("main", "master"):
        if brain.git(cerebro, "rev-parse", "--verify", "-q", "refs/heads/" + nome).returncode == 0:
            return nome
    return None


def operacao_pela_metade(cerebro: Path) -> Optional[str]:
    for marca, nome in (("MERGE_HEAD", "merge"), ("rebase-merge", "rebase"), ("rebase-apply", "rebase"),
                        ("CHERRY_PICK_HEAD", "cherry-pick")):
        r = brain.git(cerebro, "rev-parse", "--git-path", marca)
        if r.returncode == 0:
            caminho = Path(r.stdout.strip())
            if not caminho.is_absolute():
                caminho = cerebro / caminho
            if caminho.exists():
                return nome
    return None


def conferir_antes_de_commitar(cerebro: Path, mudados: Sequence[str]) -> List[str]:
    """Segredo em qualquer arquivo mudado e só-acréscimo do log: o que barra o commit."""
    erros: List[str] = []
    for rel in mudados:
        caminho = cerebro / rel
        if caminho.is_file() and rel.lower().endswith(".md"):
            for linha, tipo in brain.achar_segredos(brain.ler_texto(caminho)):
                erros.append("%s:%d parece %s" % (rel, linha, tipo))
    erros.extend(p.texto() for p in brain.checar_so_acrescimo(cerebro))
    return erros


def sincronizar(cerebro: Path) -> int:
    if not brain.eh_repo_git(cerebro):
        raise brain.ErroCerebro("%s não é um repositório git; rode o instalar.py ou `git init`." % cerebro)
    remotos = brain.git(cerebro, "remote").stdout.split()
    if not remotos:
        print("sincronizar: sem remoto configurado; nada a fazer (ligue o GitHub para sincronizar).")
        return 0
    remoto = "origin" if "origin" in remotos else remotos[0]

    r = brain.git(cerebro, "symbolic-ref", "--short", "-q", "HEAD")
    if r.returncode != 0:
        sys.stderr.write("sincronizar: pulei: o HEAD está solto (fora de uma branch). Volte para a principal.\n")
        return PULOU
    ramo = r.stdout.strip()
    principal = ramo_principal(cerebro, remoto)
    if principal and ramo != principal:
        sys.stderr.write("sincronizar: pulei: a branch atual é «%s», e a sincronia só roda na «%s».\n" % (ramo, principal))
        return PULOU

    metade = operacao_pela_metade(cerebro)
    if metade:
        raise brain.ErroCerebro("há um %s pela metade no cérebro; termine ou desfaça antes (git status mostra como)." % metade)

    # 1. commit de log/ e memoria/
    pastas = [p for p in PASTAS_SINCRONIA if (cerebro / p).is_dir()]
    commitou = None
    if pastas:
        mudados = [brain.nfc(l) for l in brain.git(
            cerebro, "status", "--porcelain", "--untracked-files=all", "--", *pastas).stdout.splitlines() if l.strip()]
        rels = [l[3:].split(" -> ")[-1].strip('"') for l in mudados]
        prefixo = brain.git(cerebro, "rev-parse", "--show-prefix").stdout.strip()
        rels = [x[len(prefixo):] if prefixo and x.startswith(prefixo) else x for x in rels]
        if rels:
            erros = conferir_antes_de_commitar(cerebro, rels)
            if erros:
                raise brain.ErroCerebro("nada foi commitado nem enviado:\n" + "\n".join("  " + e for e in erros))
            r = brain.git(cerebro, "add", "--", *pastas)
            if r.returncode != 0:
                raise brain.ErroCerebro("o `git add` falhou: %s" % r.stderr.strip())
            preparados = [l for l in brain.git(cerebro, "diff", "--cached", "--name-only", "--relative", "--",
                                               *pastas).stdout.splitlines() if l.strip()]
            if preparados:
                msg = "sincronia: log e memoria (%s)" % _rotulo()
                r = brain.git(cerebro, "commit", "-m", msg, "--", *preparados)
                if r.returncode != 0:
                    raise brain.ErroCerebro("o commit da sincronia falhou: %s" % (r.stderr.strip() or r.stdout.strip()))
                commitou = brain.git(cerebro, "rev-parse", "--short", "HEAD").stdout.strip()

    # 2. pull --rebase (só com upstream)
    tem_upstream = brain.git(cerebro, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}").returncode == 0
    if tem_upstream:
        r = brain.git(cerebro, "pull", "--rebase", "--autostash", timeout=300)
        if r.returncode != 0:
            if operacao_pela_metade(cerebro) == "rebase":
                brain.git(cerebro, "rebase", "--abort")
            raise brain.ErroCerebro(
                "o `git pull --rebase` falhou e foi desfeito; nada foi forçado. Provável conflito com o que veio "
                "de outra máquina: resolva à mão (git pull --rebase, conserte, git rebase --continue).\n%s"
                % (r.stderr.strip() or r.stdout.strip()))

    # 3. push, nunca forçado
    if tem_upstream:
        r = brain.git(cerebro, "push", timeout=300)
    else:
        r = brain.git(cerebro, "push", "-u", remoto, ramo, timeout=300)
    if r.returncode != 0:
        raise brain.ErroCerebro("o push foi recusado (nada foi forçado): %s" % (r.stderr.strip() or r.stdout.strip()))
    print("sincronizar: ok (%s%s)." % ("commit %s, " % commitou if commitou else "sem commit novo, ",
                                       "puxado e enviado" if tem_upstream else "enviado pela primeira vez"))
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    brain._utf8_stdio()
    p = argparse.ArgumentParser(prog="sincronizar.py", description="Sincroniza o cérebro com o GitHub.")
    p.add_argument("--cerebro", help="pasta do cérebro")
    args = p.parse_args(argv)
    try:
        cerebro, _ = brain.achar_cerebro(args.cerebro)
        return sincronizar(cerebro)
    except brain.ErroCerebro as e:
        sys.stderr.write("sincronizar.py: erro: %s\n" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
