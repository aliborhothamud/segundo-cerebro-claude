# -*- coding: utf-8 -*-
"""Apoio comum dos testes: cérebro temporário, git isolado, execução do brain.py.

Nenhum teste usa rede nem a pasta pessoal de verdade: HOME e USERPROFILE apontam para uma pasta temporária,
e o git roda sem a configuração global de quem roda os testes (identidade vem por variável de ambiente).
"""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Optional, Sequence

KIT = Path(__file__).resolve().parent.parent
SISTEMA = KIT / "sistema"
TEMPLATE = KIT / "template"
sys.path.insert(0, str(SISTEMA))

import brain  # noqa: E402

_GLOBAL_VAZIO = Path(tempfile.mkdtemp(prefix="sc-gitcfg-")) / "gitconfig"
_GLOBAL_VAZIO.write_text("", encoding="utf-8")

AMBIENTE_GIT = {
    "GIT_AUTHOR_NAME": "Teste",
    "GIT_AUTHOR_EMAIL": "teste@exemplo.invalid",
    "GIT_COMMITTER_NAME": "Teste",
    "GIT_COMMITTER_EMAIL": "teste@exemplo.invalid",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": str(_GLOBAL_VAZIO),
    "GIT_TERMINAL_PROMPT": "0",
}
# Vale também para o que os testes chamam dentro do processo (brain.git, sincronizar).
os.environ.update(AMBIENTE_GIT)
os.environ.pop("SEGUNDO_CEREBRO", None)


def _forcar_remocao(funcao, caminho, _info):  # Windows: objetos do git são só-leitura
    try:
        os.chmod(caminho, stat.S_IWRITE)
        funcao(caminho)
    except OSError:
        pass


def remover(pasta: Path) -> None:
    shutil.rmtree(str(pasta), onerror=_forcar_remocao)


def git(pasta: Path, *args: str, checar: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git"] + list(args), cwd=str(pasta), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if checar and r.returncode != 0:
        raise AssertionError("git %s falhou: %s" % (" ".join(args), r.stderr))
    return r


def git_init(pasta: Path) -> None:
    if git(pasta, "init", "-b", "main", checar=False).returncode != 0:
        git(pasta, "init")
        git(pasta, "symbolic-ref", "HEAD", "refs/heads/main")


def n_commits(pasta: Path) -> int:
    return int(git(pasta, "rev-list", "--count", "HEAD").stdout.strip())


class Temporario(unittest.TestCase):
    """Dá self.tmp (apagado no fim) e self.home (pasta pessoal falsa)."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="sc-teste-")).resolve()
        self.addCleanup(remover, self.tmp)
        self.home = self.tmp / "home"
        self.home.mkdir()

    def ambiente(self, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        env = dict(os.environ)
        env.update(AMBIENTE_GIT)
        env.update({"HOME": str(self.home), "USERPROFILE": str(self.home),
                    "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
        env.pop("SEGUNDO_CEREBRO", None)
        if extra:
            env.update(extra)
        return env

    def rodar_script(self, script: Path, args: Sequence[str], entrada: Optional[str] = None,
                     cwd: Optional[Path] = None, env_extra: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(script)] + list(args), cwd=str(cwd or self.tmp),
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              input=entrada, env=self.ambiente(env_extra), timeout=180)


class CerebroTeste(Temporario):
    """Dá self.cerebro: cópia do template com o brain.py em _sistema/, ainda sem git."""

    def setUp(self) -> None:
        super().setUp()
        self.cerebro = self.tmp / "cerebro"
        shutil.copytree(str(TEMPLATE), str(self.cerebro))
        for nome in ("brain.py", "sincronizar.py"):
            shutil.copy2(str(SISTEMA / nome), str(self.cerebro / "_sistema" / nome))

    def com_git(self) -> None:
        git_init(self.cerebro)
        git(self.cerebro, "add", "-A")
        git(self.cerebro, "commit", "-q", "-m", "inicial")

    def brain(self, *args: str, entrada: Optional[str] = None, cwd: Optional[Path] = None,
              com_cerebro: bool = True, env_extra: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
        pre = ["--cerebro", str(self.cerebro)] if com_cerebro else []
        return self.rodar_script(self.cerebro / "_sistema" / "brain.py", pre + list(args), entrada=entrada,
                                 cwd=cwd, env_extra=env_extra)

    def escrever(self, rel: str, texto: str) -> Path:
        caminho = self.cerebro / rel
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with open(caminho, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        return caminho

    def ler(self, rel: str) -> str:
        return (self.cerebro / rel).read_text(encoding="utf-8")

    def codigos(self, nivel: str = "erro") -> Dict[str, list]:
        res: Dict[str, list] = {}
        for p in brain.validar(self.cerebro):
            if p.nivel == nivel:
                res.setdefault(p.codigo, []).append(p)
        return res


NOTA_OK = """---
tipo: nota
created: 2026-11-01
status: ativo
---

# Nota de teste

Primeiro parágrafo da nota, que vira a descrição no MAPA. Liga para [[empresa]].
"""
