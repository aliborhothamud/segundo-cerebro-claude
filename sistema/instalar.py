#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""instalar.py: monta o segundo cérebro a partir do kit (o mesmo instalador no Mac, no Windows e no Linux).

Uso interativo (faz perguntas):
    python3 sistema/instalar.py                 (no Windows: python sistema\\instalar.py)

Sem perguntas (scripts e testes):
    python3 sistema/instalar.py --sim --destino ~/meu-cerebro --empresas 1 --nome-empresa "Minha Loja"
        [--sem-skills] [--sem-sincronia] [--agendar] [--home PASTA]

Passos: confere Python, git e Claude Code → copia template/ para o destino (recusa pasta não vazia) → cria
Projetos/, Dados/ e Privado/ ao lado → copia brain.py e sincronizar.py para <cerebro>/_sistema/ → copia as skills para
<home>/.claude/skills/ (com backup da que já existir) → grava <home>/.segundo-cerebro.json → git init e
primeiro commit → (opcional) agenda a sincronia → mostra os próximos passos.

Com --sim, a sincronia só é agendada de verdade com --agendar; sem ele, o comando é impresso.
"""

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence

if sys.version_info < (3, 9):
    sys.stderr.write("instalar.py: erro: precisa de Python 3.9 ou mais novo (este é %s).\n" % platform.python_version())
    sys.exit(1)

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "sistema"))
import brain  # noqa: E402

NOME_TAREFA = "SegundoCerebroSincronizar"
ROTULO_LAUNCHD = "com.segundo-cerebro.sincronizar"
SUBPASTAS_EMPRESA = ("clientes", "produtos", "processos", "projetos")
IGNORAR_NA_COPIA = shutil.ignore_patterns(".DS_Store", "Thumbs.db", "__pycache__", "*.pyc")


class ErroInstalacao(Exception):
    """Erro que para a instalação, com mensagem em português."""


def dizer(texto: str = "") -> None:
    print(texto, flush=True)


# --------------------------------------------------------------------------- checagens

def checar_ambiente() -> Dict[str, object]:
    """Python e git são obrigatórios; Claude Code só gera aviso."""
    git = shutil.which("git")
    if not git:
        raise ErroInstalacao("o git não está instalado. Instale em https://git-scm.com (no Windows, o "
                             "\"Git for Windows\") e rode o instalador de novo.")
    ident = subprocess.run(["git", "var", "GIT_COMMITTER_IDENT"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if ident.returncode != 0:
        raise ErroInstalacao(
            "o git ainda não sabe seu nome e e-mail (precisa deles para o primeiro commit). Rode:\n"
            '    git config --global user.name "Seu Nome"\n'
            '    git config --global user.email "voce@exemplo.com"\n'
            "e depois o instalador de novo.")
    claude = shutil.which("claude")
    return {"python": platform.python_version(), "git": git, "claude": claude}


def pasta_vazia_ou_ausente(pasta: Path) -> bool:
    return not pasta.exists() or (pasta.is_dir() and not any(pasta.iterdir()))


# --------------------------------------------------------------------------- montagem

def copiar_template(destino: Path) -> None:
    template = KIT / "template"
    if not (template / "CLAUDE.md").is_file():
        raise ErroInstalacao("não achei o template em %s (o kit está completo?)" % template)
    if destino.exists() and not destino.is_dir():
        raise ErroInstalacao("%s existe e não é uma pasta." % destino)
    if not pasta_vazia_ou_ausente(destino):
        raise ErroInstalacao("%s já existe e não está vazia. O instalador nunca sobrescreve: escolha outra "
                             "pasta (--destino) ou esvazie esta." % destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(str(template), str(destino), ignore=IGNORAR_NA_COPIA, dirs_exist_ok=True)


def datar_notas(cerebro: Path, data: str) -> None:
    """Troca o `created:` do template pela data da instalação."""
    for arq in brain.listar_md(cerebro):
        rel = brain.rel_de(cerebro, arq)
        if not brain.eh_nota(rel):
            continue
        texto = brain.ler_texto(arq)
        novo = re.sub(r"(?m)^created: \d{4}-\d{2}-\d{2}$", "created: " + data, texto, count=1)
        if novo != texto:
            brain.gravar_texto(arq, novo)


def montar_empresas(cerebro: Path, nomes: List[str]) -> List[str]:
    """Uma empresa: preenche empresa/empresa.md. Várias: areas/<empresa>/ no lugar de empresa/."""
    porta_modelo = cerebro / "empresa" / "empresa.md"
    texto_porta = brain.ler_texto(porta_modelo)
    if len(nomes) == 1:
        nome = nomes[0]
        if nome:
            brain.gravar_texto(porta_modelo, texto_porta.replace("# Minha empresa", "# " + nome, 1))
        return ["empresa"]

    slugs: List[str] = []
    for i, nome in enumerate(nomes, 1):
        slug = brain.slugificar(nome) or "empresa-%d" % i
        while slug in slugs or slug in ("empresa", "eu", "mapa"):
            slug += "-%d" % i
        slugs.append(slug)
        pasta = cerebro / "areas" / slug
        for sub in SUBPASTAS_EMPRESA:
            (pasta / sub).mkdir(parents=True, exist_ok=True)
            leia = cerebro / "empresa" / sub / "README.md"
            if leia.is_file():
                shutil.copy2(str(leia), str(pasta / sub / "README.md"))
        brain.gravar_texto(pasta / (slug + ".md"),
                           texto_porta.replace("# Minha empresa", "# " + (nome or slug), 1))
    shutil.rmtree(str(cerebro / "empresa"))

    eu = cerebro / "eu.md"
    links = ", ".join("[[%s]]" % s for s in slugs)
    brain.gravar_texto(eu, brain.ler_texto(eu).replace("A empresa: [[empresa]].", "As empresas: %s." % links))
    claude = cerebro / "CLAUDE.md"
    texto = brain.ler_texto(claude)
    antes = "- `empresa/`: o que se sabe da empresa (nota-porta `empresa.md`), com `clientes/`, `produtos/`, `processos/` e `projetos/`."
    depois = ("- `areas/<empresa>/`: uma pasta por empresa (%s), cada uma com nota-porta `<empresa>.md` e "
              "`clientes/`, `produtos/`, `processos/` e `projetos/`." % ", ".join(slugs))
    if antes in texto:
        texto = texto.replace(antes, depois)
    texto = texto.replace("o que se sabe da empresa mora em `empresa/`", "o que se sabe das empresas mora em `areas/`")
    brain.gravar_texto(claude, texto)
    return ["areas/" + s for s in slugs]


LEIAME_DADOS = """# Dados

O bruto do segundo cérebro: exports do ChatGPT e do Claude, PDFs, planilhas, dados do sistema da empresa.
Fica **fora** do cérebro e **fora** do git. O cérebro guarda só a nota compilada, em `referencias/`, com o
caminho do original aqui (`../Dados/<assunto>/...`).

Sugestão: uma pasta por assunto, e `exports/` para o histórico dos chats.
"""

LEIAME_PROJETOS = """# Projetos

O código e o trabalho que tem repositório próprio: o site, um app, uma automação, o tema da loja online.
Fica **fora** do cérebro e **fora** do git do cérebro: cada repositório tem o seu git e o seu GitHub.

Organize em prateleiras, uma pasta por área, como o cérebro (exemplos):

    Projetos/
    ├── apps/         produtos de software
    ├── clientes/     trabalho feito para cliente
    ├── _rascunhos/   teste e protótipo que talvez não vinguem
    └── _terceiros/   repositório de outra pessoa que você só baixou para ler

A ponte com o cérebro: no `CLAUDE.md` de cada repositório, uma linha apontando a nota-porta do projeto no
cérebro (ex.: `Conhecimento de negócio: <cerebro>/empresa/projetos/<projeto>.md`). Não ponha um `CLAUDE.md`
nesta pasta: todo repositório aqui dentro herdaria ele. O capítulo 1 do kit explica.
"""

LEIAME_PRIVADO = """# Privado

O sensível: salário, margem, contrato, dado pessoal de cliente, saúde. Fica fora do cérebro e fora do git.
O Claude só lê esta pasta quando você pedir.
"""


def criar_vizinhas(cerebro: Path) -> List[str]:
    criadas = []
    for nome, leiame in (("Projetos", LEIAME_PROJETOS), ("Dados", LEIAME_DADOS), ("Privado", LEIAME_PRIVADO)):
        pasta = cerebro.parent / nome
        if pasta.exists():
            continue
        pasta.mkdir(parents=True)
        brain.gravar_texto(pasta / "LEIAME.md", leiame)
        criadas.append(str(pasta))
    return criadas


def copiar_sistema(cerebro: Path) -> None:
    for nome in ("brain.py", "sincronizar.py"):
        shutil.copy2(str(KIT / "sistema" / nome), str(cerebro / "_sistema" / nome))


def copiar_skills(home: Path, carimbo: str) -> Dict[str, List[str]]:
    origem = KIT / "skills"
    destino = home / ".claude" / "skills"
    backup = home / ".claude" / "skills-backup" / carimbo  # fora de skills/, para o Claude não carregar a cópia
    feitas: List[str] = []
    guardadas: List[str] = []
    if not origem.is_dir():
        raise ErroInstalacao("não achei a pasta skills/ do kit em %s" % origem)
    destino.mkdir(parents=True, exist_ok=True)
    for pasta in sorted(p for p in origem.iterdir() if (p / "SKILL.md").is_file()):
        alvo = destino / pasta.name
        if alvo.exists() or alvo.is_symlink():
            backup.mkdir(parents=True, exist_ok=True)
            shutil.move(str(alvo), str(backup / pasta.name))
            guardadas.append(str(backup / pasta.name))
        shutil.copytree(str(pasta), str(alvo), ignore=IGNORAR_NA_COPIA)
        feitas.append(pasta.name)
    if not feitas:
        raise ErroInstalacao("a pasta skills/ do kit (%s) não tem nenhuma skill com SKILL.md" % origem)
    return {"copiadas": feitas, "backups": guardadas}


def gravar_config(home: Path, cerebro: Path, carimbo: str) -> Optional[str]:
    arq = home / brain.CONFIG_NOME
    aviso = None
    if arq.exists():
        try:
            antigo = json.loads(brain.ler_texto(arq)).get("cerebro")
        except (ValueError, AttributeError):
            antigo = None
        if antigo != str(cerebro):
            copia = arq.with_name(arq.name + ".bak-" + carimbo)
            shutil.copy2(str(arq), str(copia))
            aviso = "a configuração anterior (cérebro em %s) foi guardada em %s" % (antigo, copia)
    home.mkdir(parents=True, exist_ok=True)
    brain.gravar_texto(arq, json.dumps({"cerebro": str(cerebro)}, ensure_ascii=False, indent=2) + "\n")
    return aviso


def rodar_brain(cerebro: Path, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, str(cerebro / "_sistema" / "brain.py"), "--cerebro", str(cerebro)] + list(args),
                          capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def iniciar_git(cerebro: Path) -> str:
    r = brain.git(cerebro, "init", "-b", "main")
    if r.returncode != 0:  # git antigo, sem -b
        r = brain.git(cerebro, "init")
        if r.returncode != 0:
            raise ErroInstalacao("o `git init` falhou: %s" % r.stderr.strip())
        brain.git(cerebro, "symbolic-ref", "HEAD", "refs/heads/main")
    m = rodar_brain(cerebro, "mapa")
    if m.returncode != 0:
        raise ErroInstalacao("o `brain.py mapa` falhou:\n%s" % m.stderr.strip())
    c = rodar_brain(cerebro, "commit", "-m", "cerebro: estrutura inicial")
    if c.returncode != 0:
        raise ErroInstalacao("o primeiro commit falhou:\n%s" % c.stderr.strip())
    return brain.git(cerebro, "rev-parse", "--short", "HEAD").stdout.strip()


# --------------------------------------------------------------------------- agendamento da sincronia

def _python_sem_janela(python: str) -> str:
    """No Windows, prefere pythonw.exe (não abre janela preta a cada 30 min)."""
    p = Path(python)
    w = p.with_name("pythonw.exe")
    return str(w) if p.name.lower() == "python.exe" and w.exists() else python


def comando_agendamento(sistema: str, python: str, cerebro: Path, home: Path, intervalo: int = 30) -> Dict[str, object]:
    """Monta (sem executar) o agendamento para o sistema dado: Darwin, Windows ou Linux."""
    script = cerebro / "_sistema" / "sincronizar.py"
    if sistema == "Darwin":
        plist = home / "Library" / "LaunchAgents" / (ROTULO_LAUNCHD + ".plist")
        registro = home / "Library" / "Logs" / "segundo-cerebro-sincronizar.log"

        def esc(t: object) -> str:
            return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        conteudo = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            '<plist version="1.0">\n<dict>\n'
            "  <key>Label</key><string>%s</string>\n"
            "  <key>ProgramArguments</key>\n  <array>\n"
            "    <string>%s</string>\n    <string>%s</string>\n"
            "    <string>--cerebro</string>\n    <string>%s</string>\n"
            "  </array>\n"
            "  <key>StartInterval</key><integer>%d</integer>\n"
            "  <key>RunAtLoad</key><true/>\n"
            "  <key>StandardOutPath</key><string>%s</string>\n"
            "  <key>StandardErrorPath</key><string>%s</string>\n"
            "</dict>\n</plist>\n"
        ) % (ROTULO_LAUNCHD, esc(python), esc(script), esc(cerebro), intervalo * 60, esc(registro), esc(registro))
        cmd = ["launchctl", "load", "-w", str(plist)]
        return {"sistema": "macOS (launchd)", "arquivo": str(plist), "conteudo": conteudo,
                "comando": cmd, "texto": " ".join('"%s"' % c if " " in c else c for c in cmd)}
    if sistema == "Windows":
        acao = '"%s" "%s" --cerebro "%s"' % (_python_sem_janela(python), script, cerebro)
        cmd = ["schtasks", "/Create", "/SC", "MINUTE", "/MO", str(intervalo), "/TN", NOME_TAREFA, "/TR", acao, "/F"]
        texto = 'schtasks /Create /SC MINUTE /MO %d /TN %s /TR "%s" /F' % (intervalo, NOME_TAREFA, acao.replace('"', '\\"'))
        return {"sistema": "Windows (Agendador de Tarefas)", "arquivo": None, "conteudo": None,
                "comando": cmd, "texto": texto}
    linha = "*/%d * * * * \"%s\" \"%s\" --cerebro \"%s\" >/dev/null 2>&1  # segundo-cerebro" % (
        intervalo, python, script, cerebro)
    return {"sistema": "Linux (cron)", "arquivo": None, "conteudo": None, "linha_cron": linha,
            "comando": ["crontab", "-"],
            "texto": "(crontab -l 2>/dev/null; echo '%s') | crontab -" % linha.replace("'", "'\\''")}


def executar_agendamento(info: Dict[str, object]) -> None:
    """Agenda de verdade. Só roda fora do --sim ou com --agendar."""
    if info.get("arquivo"):
        arq = Path(str(info["arquivo"]))
        arq.parent.mkdir(parents=True, exist_ok=True)
        brain.gravar_texto(arq, str(info["conteudo"]))
        subprocess.run(["launchctl", "unload", str(arq)], capture_output=True)  # se já existia
    if "linha_cron" in info:
        atual = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        linhas = [l for l in (atual.stdout if atual.returncode == 0 else "").splitlines() if "# segundo-cerebro" not in l]
        linhas.append(str(info["linha_cron"]))
        r = subprocess.run(["crontab", "-"], input="\n".join(linhas) + "\n", capture_output=True, text=True)
    else:
        r = subprocess.run([str(c) for c in info["comando"]], capture_output=True, text=True)  # type: ignore[union-attr]
    if r.returncode != 0:
        raise ErroInstalacao("o agendamento falhou (%s): %s" % (info["sistema"], (r.stderr or r.stdout).strip()))


# --------------------------------------------------------------------------- interação

def perguntar(texto: str, padrao: str) -> str:
    try:
        resposta = input("%s [%s]: " % (texto, padrao)).strip()
    except EOFError:
        raise ErroInstalacao("não há terminal para perguntar; use --sim com as opções (veja --help).")
    return resposta or padrao


def perguntar_sim_nao(texto: str, padrao: bool) -> bool:
    r = perguntar(texto + " (s/n)", "s" if padrao else "n").lower()
    return r.startswith(("s", "y"))


# --------------------------------------------------------------------------- principal

def instalar(args: argparse.Namespace) -> int:
    home = Path(args.home).expanduser().resolve() if args.home else Path.home()
    agora = dt.datetime.now()
    carimbo = agora.strftime("%Y%m%d-%H%M%S")

    dizer("== Segundo cérebro: instalação ==")
    amb = checar_ambiente()
    dizer("ok  Python %s" % amb["python"])
    dizer("ok  git em %s" % amb["git"])
    if amb["claude"]:
        dizer("ok  Claude Code em %s" % amb["claude"])
    else:
        dizer("aviso: não achei o Claude Code (comando `claude`). O cérebro funciona sem ele, mas as skills "
              "precisam dele: instale pelo site da Anthropic (claude.com/claude-code).")

    if args.sim:
        destino = Path(args.destino).expanduser() if args.destino else home / "meu-cerebro"
        n_empresas = args.empresas
        nomes = list(args.nome_empresa or [])
        com_skills = not args.sem_skills
        quer_agendar = not args.sem_sincronia
        agendar_de_verdade = quer_agendar and args.agendar
    else:
        destino = Path(perguntar("Onde criar o cérebro?", args.destino or str(home / "meu-cerebro"))).expanduser()
        resposta = perguntar("Quantas empresas ele vai cobrir?", str(args.empresas))
        if not resposta.isdigit():
            raise ErroInstalacao("«%s» não é um número de empresas." % resposta)
        n_empresas = int(resposta)
        nomes = []
        for i in range(n_empresas):
            if args.nome_empresa and i < len(args.nome_empresa):
                sugerido = args.nome_empresa[i]
            else:
                sugerido = "Minha empresa" if n_empresas == 1 else "Empresa %d" % (i + 1)
            nomes.append(perguntar("Nome da empresa %d" % (i + 1), sugerido))
        com_skills = not args.sem_skills and perguntar_sim_nao("Instalar as 6 skills no Claude Code?", True)
        quer_agendar = not args.sem_sincronia and perguntar_sim_nao(
            "Agendar a sincronia com o GitHub a cada 30 min? (só envia depois que você ligar um remoto)", False)
        agendar_de_verdade = quer_agendar

    if n_empresas < 1:
        raise ErroInstalacao("--empresas precisa ser 1 ou mais.")
    while len(nomes) < n_empresas:
        nomes.append("" if n_empresas == 1 else "Empresa %d" % (len(nomes) + 1))
    nomes = nomes[:n_empresas]
    cerebro = destino.resolve()

    copiar_template(cerebro)
    datar_notas(cerebro, agora.strftime("%Y-%m-%d"))
    portas = montar_empresas(cerebro, nomes)
    dizer("ok  cérebro criado em %s (%s)" % (cerebro, ", ".join(portas)))
    for criada in criar_vizinhas(cerebro):
        dizer("ok  criada %s (fora do cérebro e do git)" % criada)
    copiar_sistema(cerebro)
    dizer("ok  brain.py e sincronizar.py copiados para _sistema/")

    if com_skills:
        sk = copiar_skills(home, carimbo)
        dizer("ok  %d skills em %s: %s" % (len(sk["copiadas"]), home / ".claude" / "skills", ", ".join(sk["copiadas"])))
        for b in sk["backups"]:
            dizer("    a versão anterior foi guardada em %s" % b)
    else:
        dizer("--  skills não instaladas (--sem-skills)")

    aviso = gravar_config(home, cerebro, carimbo)
    dizer("ok  configuração em %s" % (home / brain.CONFIG_NOME))
    if aviso:
        dizer("    " + aviso)

    hash_ = iniciar_git(cerebro)
    dizer("ok  git iniciado na branch main, primeiro commit %s" % hash_)
    v = rodar_brain(cerebro, "validar")
    resumo = (v.stdout.strip().splitlines() or ["(sem saída)"])[-1]
    if v.returncode != 0:
        raise ErroInstalacao("o cérebro recém-criado não passou no validar:\n%s" % (v.stdout + v.stderr).strip())
    dizer("ok  brain.py validar: %s" % resumo)

    python = sys.executable or ("python" if os.name == "nt" else "python3")
    if quer_agendar:
        info = comando_agendamento(platform.system(), python, cerebro, home)
        if agendar_de_verdade:
            executar_agendamento(info)
            dizer("ok  sincronia agendada a cada 30 min (%s)" % info["sistema"])
        else:
            dizer("--  sincronia não agendada (--sim sem --agendar). Para agendar (%s):" % info["sistema"])
            if info.get("arquivo"):
                dizer("    1. grave este arquivo em %s:" % info["arquivo"])
                dizer("\n".join("       " + l for l in str(info["conteudo"]).splitlines()))
                dizer("    2. rode: %s" % info["texto"])
            else:
                dizer("    rode: %s" % info["texto"])
    else:
        dizer("--  sincronia não agendada")

    py = "python" if os.name == "nt" else "python3"
    dizer("")
    dizer("== Pronto. Próximos passos ==")
    dizer("1. Leia o COMECE-AQUI.md do cérebro (2 minutos) e abra a pasta %s no Obsidian (Abrir pasta como cofre)." % cerebro)
    dizer("2. Abra o Claude Code nela:  cd \"%s\"  e depois  claude" % cerebro)
    dizer("3. Siga o prompts/02-primeira-estrutura.md do kit para trazer o histórico dos seus chats.")
    dizer("4. Crie um repositório PRIVADO no GitHub e ligue:  git remote add origin <url>  e  git push -u origin main")
    dizer("5. Confira quando quiser:  %s \"%s\"  validar" % (py, cerebro / "_sistema" / "brain.py"))
    return 0


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="instalar.py", description="Instala o segundo cérebro (método Central).")
    p.add_argument("--sim", action="store_true", help="sem perguntas: usa as opções e os padrões")
    p.add_argument("--destino", help="pasta do cérebro (padrão: <home>/meu-cerebro)")
    p.add_argument("--empresas", type=int, default=1, help="quantas empresas (2 ou mais: areas/<empresa>/)")
    p.add_argument("--nome-empresa", action="append", help="nome da empresa (repita para várias)")
    p.add_argument("--sem-skills", action="store_true", help="não copia as skills para ~/.claude/skills")
    p.add_argument("--sem-sincronia", action="store_true", help="não agenda nem mostra o agendamento")
    p.add_argument("--agendar", action="store_true", help="com --sim: agenda a sincronia de verdade")
    p.add_argument("--home", help="pasta usada no lugar da sua pasta pessoal (para testes)")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    brain._utf8_stdio()
    args = _parser().parse_args(argv)
    try:
        return instalar(args)
    except (ErroInstalacao, brain.ErroCerebro) as e:
        sys.stderr.write("instalar.py: erro: %s\n" % e)
        return 1
    except KeyboardInterrupt:
        sys.stderr.write("\ninstalar.py: interrompido; o que já foi criado ficou no disco.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
