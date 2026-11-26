#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""brain.py: o núcleo do segundo cérebro (kit segundo-cerebro-claude, método Central).

Uso:  python3 brain.py [--cerebro PASTA] [--json] <subcomando> [opções]
      (no Windows, `python` no lugar de `python3`)

Subcomandos:
  onde         mostra onde está o cérebro
  log          acrescenta uma entrada no log do mês (log/AAAA-MM.md)
  decisao      cria decisoes/AAAA-MM-DD-titulo.md e a entrada `decisao` no log
  referencia   cria referencias/AAAA-MM-DD-titulo.md e a entrada `ingestao` no log
  memoria      cria ou acrescenta uma memória em memoria/
  mapa         regenera o MAPA.md
  validar      confere frontmatter, wikilinks, log, só-acréscimo, segredos e repo ou arquivo pesado dentro
  buscar       procura termos nas notas e devolve arquivo:linha
  commit       commita só as pastas do cérebro (nunca `git add -A`)

Como o cérebro é achado, nesta ordem:
  --cerebro > variável SEGUNDO_CEREBRO > ~/.segundo-cerebro.json ({"cerebro": "..."})
  > subindo do diretório atual até achar _sistema/brain.py.

Só biblioteca padrão, Python 3.9+, macOS, Windows e Linux. Erro sai no stderr, em
português, com código 1. Nunca falha em silêncio.
"""

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

VERSAO = "1.1.0"
CONFIG_NOME = ".segundo-cerebro.json"

# marca, persona e formato: o módulo opcional de marketing e conteúdo (v1.1, prompts/08).
TIPOS_NOTA = ("nota", "projeto", "area", "decisao", "referencia", "perfil", "memoria", "marca", "persona", "formato")
STATUS_NOTA = ("ativo", "rascunho", "arquivado", "proposta")
TIPOS_LOG = ("entrega", "decisao", "ingestao", "revisao", "nota")
ROTULOS_LOG = ("fiz", "decidi", "pendente", "fonte")
SECOES_DECISAO = ("Contexto", "Decisão", "Consequências", "Alternativas")

# Pastas que nunca são lidas: configuração de app, git e lixo de ferramenta.
PASTAS_IGNORADAS = {".git", ".obsidian", "node_modules", ".trash", "__pycache__"}
# Arquivos de sistema: não são notas, então não pedem frontmatter.
ARQUIVOS_SISTEMA = {"CLAUDE.md", "MAPA.md", "README.md"}
# O que o `commit` pode adicionar. Nada fora desta lista entra pelo brain.py.
CAMINHOS_CEREBRO = (
    "CLAUDE.md", "eu.md", "MAPA.md", "COMECE-AQUI.md", ".gitignore",
    "empresa", "areas", "decisoes", "referencias", "log", "memoria", "_sistema", ".obsidian",
)
DIAS_PROPOSTA_VELHA = 14
DIAS_PROJETO_PARADO = 14
LIMITE_EU = 80
LIMITE_CLAUDE = 200
# Arquivo acima disto não é texto de cérebro: vai para ../Dados/ ou para a nuvem, e a nota guarda o caminho.
LIMITE_PESADO_MB = 5


class ErroCerebro(Exception):
    """Erro esperado, com mensagem em português para a pessoa."""


@dataclass
class Problema:
    nivel: str      # "erro" ou "aviso"
    codigo: str     # frontmatter, wikilink, log, so-acrescimo, segredo, ...
    arquivo: str    # relativo ao cérebro, com /
    linha: int      # 0 quando é o arquivo todo
    mensagem: str

    def texto(self) -> str:
        onde = self.arquivo + (":%d" % self.linha if self.linha else "")
        rotulo = "ERRO " if self.nivel == "erro" else "aviso"
        return "%s %s [%s] %s" % (rotulo, onde, self.codigo, self.mensagem)


# --------------------------------------------------------------------------- utilidades

def nfc(texto: str) -> str:
    """Normaliza para NFC (o macOS grava nome de arquivo em NFD)."""
    return unicodedata.normalize("NFC", texto)


def sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def normalizar_busca(texto: str) -> str:
    return sem_acento(texto).lower()


def slugificar(texto: str, maximo: int = 60) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", sem_acento(texto).lower()).strip("-")
    if len(base) > maximo:
        base = base[:maximo].rstrip("-")
    return base


def hoje() -> dt.date:
    return dt.date.today()


def ler_texto(caminho: Path) -> str:
    """Lê em UTF-8, tira BOM e normaliza fim de linha para \\n."""
    dados = caminho.read_bytes()
    texto = dados.decode("utf-8", errors="replace")
    if texto.startswith("\ufeff"):
        texto = texto[1:]
    return texto.replace("\r\n", "\n").replace("\r", "\n")


def gravar_texto(caminho: Path, texto: str) -> None:
    """Grava em UTF-8 com \\n em qualquer sistema (o git e o Obsidian lidam bem)."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def acrescentar_texto(caminho: Path, texto: str) -> None:
    """Acrescenta no fim sem reescrever o que já existe (o log é só acréscimo)."""
    with open(caminho, "a", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def yaml_valor(valor: str) -> str:
    """Escreve um valor de frontmatter, entre aspas quando precisa."""
    v = " ".join(str(valor).split())
    if not v:
        return '""'
    precisa = (
        re.search(r"[:#\[\]{}\"'`|>&*!%@,]", v) is not None
        or v[0] in "-?"
        or v.lower() in ("yes", "no", "true", "false", "null", "on", "off", "~")
    )
    if precisa:
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return v


def _valor_yaml(cru: str) -> str:
    v = cru.strip()
    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
        return v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(v) >= 2 and v[0] == "'" and v[-1] == "'":
        return v[1:-1].replace("''", "'")
    # comentário no fim da linha (só fora de aspas)
    m = re.search(r"\s#", v)
    if m:
        v = v[: m.start()].rstrip()
    return v


def separar_frontmatter(texto: str) -> Tuple[Optional[Dict[str, str]], int, str, Optional[str]]:
    """Devolve (campos ou None, nº de linhas do bloco, corpo, erro de formato ou None)."""
    linhas = texto.split("\n")
    if not linhas or linhas[0].strip() != "---":
        return None, 0, texto, None
    for i in range(1, len(linhas)):
        if linhas[i].strip() == "---":
            campos: Dict[str, str] = {}
            erro = None
            for j in range(1, i):
                linha = linhas[j]
                if not linha.strip() or linha.lstrip().startswith("#"):
                    continue
                if linha.startswith((" ", "\t", "- ")):
                    continue  # item de lista em várias linhas: aceito, não interpretado
                m = re.match(r"^([A-Za-z_][\w-]*)\s*:(.*)$", linha)
                if not m:
                    erro = erro or "linha %d do frontmatter fora do formato `chave: valor`" % (j + 1)
                    continue
                campos[m.group(1)] = _valor_yaml(m.group(2))
            return campos, i + 1, "\n".join(linhas[i + 1:]), erro
    return None, 0, texto, "o frontmatter abre com --- e nunca fecha"


def mascarar_codigo(texto: str) -> str:
    """Troca por espaços o que está em bloco de código, crase ou comentário HTML.

    Mantém o número de linhas e colunas, para o arquivo:linha continuar certo.
    Serve para não cobrar wikilink de exemplo (`[[nome]]` dentro de crase).
    """
    def apagar(m: "re.Match[str]") -> str:
        return re.sub(r"[^\n]", " ", m.group(0))

    linhas = texto.split("\n")
    saida = []
    cerca = None
    for linha in linhas:
        marca = re.match(r"^\s*(```+|~~~+)", linha)
        if cerca:
            saida.append(" " * len(linha))
            if marca and marca.group(1)[0] == cerca[0] and len(marca.group(1)) >= len(cerca):
                cerca = None
            continue
        if marca:
            cerca = marca.group(1)
            saida.append(" " * len(linha))
            continue
        saida.append(linha)
    texto = "\n".join(saida)
    texto = re.sub(r"<!--.*?-->", apagar, texto, flags=re.S)
    texto = re.sub(r"`[^`\n]*`", apagar, texto)
    return texto


RE_WIKILINK = re.compile(r"!?\[\[([^\[\]\n]+?)\]\]")


def alvo_do_wikilink(conteudo: str) -> str:
    return conteudo.split("|", 1)[0].split("#", 1)[0].strip()


def wikilinks(texto: str) -> List[Tuple[int, str]]:
    """Lista (linha, alvo) dos wikilinks fora de código."""
    achados = []
    for n, linha in enumerate(mascarar_codigo(texto).split("\n"), 1):
        for m in RE_WIKILINK.finditer(linha):
            achados.append((n, alvo_do_wikilink(m.group(1))))
    return achados


PADROES_SEGREDO = (
    ("chave de API (sk-)", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}")),
    ("token do GitHub", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("chave da AWS (AKIA)", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token JWT (eyJ...)", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}")),
    ("token de chat (xox-)", re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{8,}")),
    ("senha escrita (senha:)", re.compile(r"(?i)\bsenha\s*:\s*\S")),
    ("senha escrita (password=)", re.compile(r"(?i)\bpassword\s*=\s*\S")),
    ("CPF", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
)


def achar_segredos(texto: str) -> List[Tuple[int, str]]:
    """Lista (linha, tipo) de tudo que parece segredo ou CPF."""
    achados = []
    for n, linha in enumerate(texto.split("\n"), 1):
        for nome, padrao in PADROES_SEGREDO:
            if padrao.search(linha):
                achados.append((n, nome))
    return achados


def omitir_segredos(linha: str) -> str:
    for _, padrao in PADROES_SEGREDO:
        linha = padrao.sub("‹segredo omitido›", linha)
    return linha


def data_valida(texto: str) -> Optional[dt.date]:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", texto or ""):
        return None
    try:
        return dt.date.fromisoformat(texto)
    except ValueError:
        return None


# --------------------------------------------------------------------------- achar o cérebro

def caminho_config(home: Optional[Path] = None) -> Path:
    return (home or Path.home()) / CONFIG_NOME


def ler_config(home: Optional[Path] = None) -> Optional[Path]:
    arq = caminho_config(home)
    if not arq.is_file():
        return None
    try:
        dados = json.loads(ler_texto(arq))
    except ValueError as e:
        raise ErroCerebro('não consegui ler %s (%s). O formato é {"cerebro": "/caminho/do/cerebro"}.' % (arq, e))
    caminho = dados.get("cerebro") if isinstance(dados, dict) else None
    if not caminho:
        raise ErroCerebro('%s não tem a chave "cerebro". O formato é {"cerebro": "/caminho/do/cerebro"}.' % arq)
    return Path(os.path.expanduser(str(caminho)))


def _conferir_cerebro(pasta: Path, origem: str) -> Path:
    if not pasta.is_dir():
        raise ErroCerebro("o cérebro indicado por %s não existe: %s" % (origem, pasta))
    if not (pasta / "_sistema").is_dir():
        raise ErroCerebro(
            "%s (indicado por %s) não parece um cérebro: falta a pasta _sistema/. "
            "Confira o caminho ou rode o instalar.py." % (pasta, origem))
    return pasta.resolve()


def achar_cerebro(argumento: Optional[str] = None, cwd: Optional[Path] = None) -> Tuple[Path, str]:
    """Devolve (pasta do cérebro, de onde veio)."""
    if argumento:
        return _conferir_cerebro(Path(argumento).expanduser(), "--cerebro"), "argumento"
    env = os.environ.get("SEGUNDO_CEREBRO")
    if env:
        return _conferir_cerebro(Path(env).expanduser(), "a variável SEGUNDO_CEREBRO"), "variavel"
    cfg = ler_config()
    if cfg is not None:
        return _conferir_cerebro(cfg, "~/%s" % CONFIG_NOME), "config"
    atual = Path(cwd or Path.cwd()).resolve()
    for pasta in [atual] + list(atual.parents):
        if (pasta / "_sistema" / "brain.py").is_file():
            return pasta, "pasta-atual"
    raise ErroCerebro(
        "não achei o cérebro. Passe --cerebro <pasta>, defina a variável SEGUNDO_CEREBRO "
        "ou rode o instalar.py (ele grava ~/%s)." % CONFIG_NOME)


# --------------------------------------------------------------------------- git

def git(pasta: Path, *args: str, timeout: int = 120, entrada: Optional[str] = None) -> subprocess.CompletedProcess:
    """Roda git na pasta. Levanta ErroCerebro se o git não estiver instalado."""
    env = dict(os.environ)
    env.setdefault("GIT_TERMINAL_PROMPT", "0")
    try:
        return subprocess.run(
            ["git", "-c", "core.quotepath=false"] + list(args),
            cwd=str(pasta), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, env=env, input=entrada,
        )
    except FileNotFoundError:
        raise ErroCerebro("o git não está instalado (ou não está no PATH). Instale em https://git-scm.com e rode de novo.")
    except subprocess.TimeoutExpired:
        raise ErroCerebro("o git demorou mais de %d s em `git %s` e foi interrompido." % (timeout, " ".join(args)))


def eh_repo_git(pasta: Path) -> bool:
    try:
        r = git(pasta, "rev-parse", "--is-inside-work-tree")
    except ErroCerebro:
        return False
    return r.returncode == 0 and r.stdout.strip() == "true"


def tem_head(pasta: Path) -> bool:
    try:
        return git(pasta, "rev-parse", "--verify", "-q", "HEAD").returncode == 0
    except ErroCerebro:
        return False


def git_no_head(pasta: Path, subpasta: str) -> List[str]:
    """Arquivos da subpasta no último commit, relativos ao cérebro."""
    r = git(pasta, "ls-tree", "-r", "--name-only", "HEAD", "--", subpasta)
    if r.returncode != 0:
        return []
    return [nfc(l) for l in r.stdout.splitlines() if l.strip()]


def git_conteudo_head(pasta: Path, rel: str) -> Optional[str]:
    r = git(pasta, "show", "HEAD:./%s" % rel)
    if r.returncode != 0:
        return None
    return r.stdout.replace("\r\n", "\n")


def git_mudados(pasta: Path) -> Set[str]:
    """Arquivos mudados ou novos desde o HEAD, relativos ao cérebro."""
    mudados: Set[str] = set()
    r = git(pasta, "diff", "--name-only", "--relative", "HEAD")
    if r.returncode == 0:
        mudados.update(nfc(l) for l in r.stdout.splitlines() if l.strip())
    r = git(pasta, "ls-files", "--others", "--exclude-standard")
    if r.returncode == 0:
        mudados.update(nfc(l) for l in r.stdout.splitlines() if l.strip())
    return mudados


# --------------------------------------------------------------------------- arquivos e índice

def _pastas_a_ler(raiz: str, dirs: List[str]) -> List[str]:
    """Tira as pastas ignoradas e os repositórios aninhados (o validar acusa esses à parte)."""
    return sorted(d for d in dirs if d not in PASTAS_IGNORADAS and not os.path.exists(os.path.join(raiz, d, ".git")))


def listar_md(cerebro: Path) -> List[Path]:
    res = []
    for raiz, dirs, arqs in os.walk(cerebro):
        dirs[:] = _pastas_a_ler(raiz, dirs)
        for a in sorted(arqs):
            if a.lower().endswith(".md"):
                res.append(Path(raiz) / a)
    return res


def rel_de(cerebro: Path, caminho: Path) -> str:
    return nfc(caminho.relative_to(cerebro).as_posix())


def indexar_nomes(cerebro: Path) -> Dict[str, List[str]]:
    """Nome (sem .md, minúsculo) → caminhos relativos. Anexos entram com a extensão."""
    indice: Dict[str, List[str]] = {}
    for raiz, dirs, arqs in os.walk(cerebro):
        dirs[:] = _pastas_a_ler(raiz, dirs)
        for a in arqs:
            rel = rel_de(cerebro, Path(raiz) / a)
            nome = nfc(a)
            chave = nome[:-3] if nome.lower().endswith(".md") else nome
            indice.setdefault(chave.lower(), []).append(rel)
    return indice


def resolve_wikilink(alvo: str, indice: Dict[str, List[str]], extras: Iterable[str] = ()) -> bool:
    a = nfc(alvo).strip().replace("\\", "/")
    if not a:
        return False
    if a.lower().endswith(".md"):
        a = a[:-3]
    if a.lower() in {nfc(e).lower() for e in extras}:
        return True
    chave = a.split("/")[-1].lower()
    candidatos = indice.get(chave, [])
    if "/" not in a:
        return bool(candidatos)
    for c in candidatos:
        sem_ext = c[:-3] if c.lower().endswith(".md") else c
        if sem_ext.lower() == a.lower() or sem_ext.lower().endswith("/" + a.lower()):
            return True
    return False


def eh_log(rel: str) -> bool:
    return rel.startswith("log/")


def eh_sistema(rel: str) -> bool:
    return rel.startswith("_sistema/")


def eh_arquivo_de_sistema(rel: str) -> bool:
    return rel.split("/")[-1] in ARQUIVOS_SISTEMA


def eh_nota(rel: str) -> bool:
    """Nota = .md que pede frontmatter: fora de log/, _sistema/ e dos arquivos de sistema."""
    return not (eh_log(rel) or eh_sistema(rel) or eh_arquivo_de_sistema(rel))


def secoes(corpo: str) -> Dict[str, str]:
    """Título de `## seção` (sem acento, minúsculo) → conteúdo."""
    res: Dict[str, str] = {}
    atual = None
    buf: List[str] = []
    for linha in corpo.split("\n"):
        m = re.match(r"^##\s+(.+?)\s*$", linha)
        if m and not linha.startswith("###"):
            if atual is not None:
                res[atual] = "\n".join(buf).strip()
            atual = normalizar_busca(m.group(1))
            buf = []
        elif atual is not None:
            buf.append(linha)
    if atual is not None:
        res[atual] = "\n".join(buf).strip()
    return res


# --------------------------------------------------------------------------- validação

RE_CAB_LOG = re.compile(r"^## \[(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\] (.+) · ([^\s·]+)\s*$")
RE_LINHA_LOG = re.compile(r"^- ([^\s:]+): (.*\S.*)$")
RE_NOME_LOG = re.compile(r"^log/(\d{4}-\d{2})\.md$")
RE_NOME_DECISAO = re.compile(r"^decisoes/(\d{4}-\d{2}-\d{2})-(.+)\.md$")


def validar_log_texto(rel: str, texto: str) -> List[Problema]:
    """Confere o formato de um log/AAAA-MM.md."""
    probs: List[Problema] = []
    m = RE_NOME_LOG.match(rel)
    if not m:
        return [Problema("erro", "log", rel, 0,
                         "arquivo de log fora do padrão: o nome é log/AAAA-MM.md, sem subpasta")]
    mes = m.group(1)
    _, n_fm, _, erro_fm = separar_frontmatter(texto)
    if erro_fm:
        probs.append(Problema("erro", "frontmatter", rel, 1, erro_fm))
    linhas = texto.split("\n")
    em_entrada = False
    cab_linha = 0
    n_itens = 0

    def fechar() -> None:
        if em_entrada and n_itens == 0:
            probs.append(Problema("erro", "log", rel, cab_linha,
                                  "entrada sem nenhuma linha `- fiz:`, `- decidi:`, `- pendente:` ou `- fonte:`"))

    for idx in range(n_fm, len(linhas)):
        linha = linhas[idx].rstrip()
        num = idx + 1
        if linha.startswith("## "):
            fechar()
            em_entrada, cab_linha, n_itens = True, num, 0
            c = RE_CAB_LOG.match(linha)
            if not c:
                probs.append(Problema("erro", "log", rel, num,
                                      "cabeçalho fora do formato `## [AAAA-MM-DD HH:MM] assunto · tipo`"))
                continue
            data, hora, _, tipo = c.groups()
            if data_valida(data) is None:
                probs.append(Problema("erro", "log", rel, num, "data inválida: %s" % data))
            elif not data.startswith(mes):
                probs.append(Problema("erro", "log", rel, num,
                                      "a entrada é de %s, mas o arquivo é do mês %s" % (data, mes)))
            if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", hora):
                probs.append(Problema("erro", "log", rel, num, "hora inválida: %s" % hora))
            if tipo not in TIPOS_LOG:
                probs.append(Problema("erro", "log", rel, num,
                                      "tipo «%s» inválido; use um de: %s" % (tipo, ", ".join(TIPOS_LOG))))
            continue
        if not em_entrada or not linha.strip():
            continue  # antes da primeira entrada vale texto livre (título, explicação)
        n_itens += 1  # linha errada também conta: o erro dela já diz o que fazer
        item = RE_LINHA_LOG.match(linha)
        if not item or item.group(1) not in ROTULOS_LOG:
            probs.append(Problema("erro", "log", rel, num,
                                  "linha fora do formato: dentro de uma entrada só valem "
                                  "`- fiz:`, `- decidi:`, `- pendente:` e `- fonte:`"))
    fechar()
    return probs


def validar_conteudo(rel: str, texto: str, indice: Dict[str, List[str]],
                     extras: Iterable[str] = ()) -> List[Problema]:
    """Valida um arquivo pelo conteúdo (sem olhar o git)."""
    probs: List[Problema] = []
    for n, tipo in achar_segredos(texto):
        probs.append(Problema("erro", "segredo", rel, n,
                              "parece %s. Segredo e CPF não entram no cérebro: tire o valor e "
                              "escreva só onde ele mora (ex.: no gerenciador de senhas)." % tipo))
    if eh_sistema(rel):
        return probs

    nome = rel.split("/")[-1]
    for n, alvo in wikilinks(texto):
        if not resolve_wikilink(alvo, indice, extras):
            dica = " Rode `brain.py mapa` para regenerar o índice." if rel == "MAPA.md" else ""
            probs.append(Problema("erro", "wikilink", rel, n,
                                  "[[%s]] não resolve: nenhum arquivo com esse nome no cérebro.%s" % (alvo, dica)))

    if eh_log(rel):
        if nome != "README.md":
            probs.extend(validar_log_texto(rel, texto))
        return probs

    if rel == "eu.md":
        n_linhas = len(texto.rstrip("\n").split("\n"))
        if n_linhas > LIMITE_EU:
            probs.append(Problema("erro", "tamanho", rel, 0,
                                  "eu.md tem %d linhas; o teto é %d. Junte linhas parecidas e mande o que "
                                  "é de um assunto só para memoria/." % (n_linhas, LIMITE_EU)))
    if rel == "CLAUDE.md":
        n_linhas = len(texto.rstrip("\n").split("\n"))
        if n_linhas >= LIMITE_CLAUDE:
            probs.append(Problema("erro", "tamanho", rel, 0,
                                  "CLAUDE.md tem %d linhas; precisa ficar abaixo de %d." % (n_linhas, LIMITE_CLAUDE)))
        if not re.search(r"(?m)^@eu\.md\s*$", texto):
            probs.append(Problema("erro", "estrutura", rel, 0,
                                  "CLAUDE.md precisa importar o eu.md com uma linha `@eu.md`."))

    if not eh_nota(rel):
        return probs

    campos, _, corpo, erro_fm = separar_frontmatter(texto)
    if erro_fm:
        probs.append(Problema("erro", "frontmatter", rel, 1, erro_fm))
    if campos is None:
        probs.append(Problema("erro", "frontmatter", rel, 1,
                              "nota sem frontmatter. Comece com ---, tipo, created (AAAA-MM-DD) e status, e feche com ---."))
        return probs
    tipo = campos.get("tipo", "")
    if not tipo:
        probs.append(Problema("erro", "frontmatter", rel, 1, "falta `tipo:` (%s)" % "|".join(TIPOS_NOTA)))
    elif tipo not in TIPOS_NOTA:
        probs.append(Problema("erro", "frontmatter", rel, 1,
                              "tipo «%s» inválido; use um de: %s" % (tipo, ", ".join(TIPOS_NOTA))))
    criado = campos.get("created", "")
    if not criado:
        probs.append(Problema("erro", "frontmatter", rel, 1, "falta `created:` (AAAA-MM-DD)"))
    elif data_valida(criado) is None:
        probs.append(Problema("erro", "frontmatter", rel, 1, "created «%s» não é uma data AAAA-MM-DD" % criado))
    status = campos.get("status", "")
    if not status:
        probs.append(Problema("erro", "frontmatter", rel, 1, "falta `status:` (%s)" % "|".join(STATUS_NOTA)))
    elif status not in STATUS_NOTA:
        probs.append(Problema("erro", "frontmatter", rel, 1,
                              "status «%s» inválido; use um de: %s" % (status, ", ".join(STATUS_NOTA))))
    revisado = campos.get("revisado", "")
    if revisado and data_valida(revisado) is None:
        probs.append(Problema("erro", "frontmatter", rel, 1, "revisado «%s» não é uma data AAAA-MM-DD" % revisado))

    if rel.startswith("decisoes/") or tipo == "decisao":
        probs.extend(_validar_decisao(rel, campos, corpo))
    if rel.startswith("referencias/") or tipo == "referencia":
        probs.extend(_validar_referencia(rel, campos, corpo))
    if rel.startswith("memoria/") and tipo and tipo != "memoria":
        probs.append(Problema("aviso", "tipo", rel, 1, "nota em memoria/ com tipo «%s» (o esperado é memoria)" % tipo))
    return probs


def _validar_decisao(rel: str, campos: Dict[str, str], corpo: str) -> List[Problema]:
    probs: List[Problema] = []
    if rel.startswith("decisoes/"):
        m = RE_NOME_DECISAO.match(rel)
        if not m or data_valida(m.group(1)) is None:
            probs.append(Problema("erro", "decisao", rel, 0,
                                  "decisão fora do padrão de nome decisoes/AAAA-MM-DD-titulo.md"))
        if campos.get("tipo") != "decisao":
            probs.append(Problema("erro", "decisao", rel, 1, "nota em decisoes/ precisa de `tipo: decisao`"))
    tem = secoes(corpo)
    for secao in SECOES_DECISAO:
        chave = normalizar_busca(secao)
        if chave not in tem:
            probs.append(Problema("erro", "decisao", rel, 0, "falta a seção `## %s`" % secao))
        elif not tem[chave]:
            probs.append(Problema("erro", "decisao", rel, 0,
                                  "a seção `## %s` está vazia (sem informação, escreva «não discutido»)" % secao))
    sub = campos.get("substitui")
    if sub is not None and sub != "" and not re.fullmatch(r"\[\[[^\[\]]+\]\]", sub.strip()):
        probs.append(Problema("erro", "decisao", rel, 1, "`substitui:` precisa ser um wikilink: \"[[nome-da-decisao]]\""))
    return probs


def _validar_referencia(rel: str, campos: Dict[str, str], corpo: str) -> List[Problema]:
    probs: List[Problema] = []
    if rel.startswith("referencias/") and campos.get("tipo") != "referencia":
        probs.append(Problema("erro", "referencia", rel, 1, "nota em referencias/ precisa de `tipo: referencia`"))
    fonte = campos.get("fonte", "").strip()
    if not fonte:
        probs.append(Problema("erro", "referencia", rel, 1,
                              "falta `fonte:` (a URL ou o caminho do original em ../Dados/)"))
    elif not re.match(r"(?i)^(https?://|\.\./Dados/)", fonte):
        probs.append(Problema("aviso", "referencia", rel, 1,
                              "a fonte «%s» não é URL nem caminho em ../Dados/" % fonte))
    tem = secoes(corpo)
    if "por que importa" not in tem:
        probs.append(Problema("erro", "referencia", rel, 0, "falta a seção `## Por que importa`"))
    elif not tem["por que importa"]:
        probs.append(Problema("erro", "referencia", rel, 0, "a seção `## Por que importa` está vazia"))
    return probs


def checar_so_acrescimo(cerebro: Path) -> List[Problema]:
    """Compara cada log/AAAA-MM.md com o último commit: linha antiga não muda nem some."""
    probs: List[Problema] = []
    if not tem_head(cerebro):
        return probs
    for rel in git_no_head(cerebro, "log"):
        if not RE_NOME_LOG.match(rel):
            continue
        antigo = git_conteudo_head(cerebro, rel)
        if antigo is None:
            continue
        caminho = cerebro / rel
        if not caminho.is_file():
            probs.append(Problema("erro", "so-acrescimo", rel, 0,
                                  "o arquivo de log foi apagado, e o log é só acréscimo. "
                                  "Restaure com `git checkout HEAD -- %s`." % rel))
            continue
        velhas = [l.rstrip() for l in antigo.split("\n")]
        while velhas and velhas[-1] == "":
            velhas.pop()
        novas = [l.rstrip() for l in ler_texto(caminho).split("\n")]
        for i, linha in enumerate(velhas):
            if i >= len(novas) or novas[i] != linha:
                probs.append(Problema(
                    "erro", "so-acrescimo", rel, i + 1,
                    "linha antiga alterada ou apagada (no último commit era: «%s»). O log é só acréscimo: "
                    "desfaça com `git checkout HEAD -- %s` e acrescente a correção no fim." % (linha[:120], rel)))
                break
    return probs


def checar_decisoes_intactas(cerebro: Path) -> List[Problema]:
    """Decisão commitada não se edita; só `status:` e `atualizado:` podem mudar (aceite ou veto)."""
    probs: List[Problema] = []
    if not tem_head(cerebro):
        return probs
    for rel in git_no_head(cerebro, "decisoes"):
        if not rel.endswith(".md") or rel.endswith("README.md"):
            continue
        antigo = git_conteudo_head(cerebro, rel)
        if antigo is None:
            continue
        caminho = cerebro / rel
        if not caminho.is_file():
            probs.append(Problema("erro", "decisao-editada", rel, 0,
                                  "decisão commitada foi apagada. Decisão antiga não some: "
                                  "restaure com `git checkout HEAD -- %s`; para mudar de ideia, crie outra com --substitui." % rel))
            continue
        c_velho, _, corpo_velho, _ = separar_frontmatter(antigo)
        c_novo, _, corpo_novo, _ = separar_frontmatter(ler_texto(caminho))
        livres = {"status", "atualizado"}
        fm_velho = {k: v for k, v in (c_velho or {}).items() if k not in livres}
        fm_novo = {k: v for k, v in (c_novo or {}).items() if k not in livres}

        def limpo(t: str) -> List[str]:
            ls = [l.rstrip() for l in t.split("\n")]
            while ls and ls[-1] == "":
                ls.pop()
            return ls

        if fm_velho != fm_novo or limpo(corpo_velho) != limpo(corpo_novo):
            probs.append(Problema("erro", "decisao-editada", rel, 0,
                                  "decisão já commitada foi editada. Decisão antiga não se edita: desfaça com "
                                  "`git checkout HEAD -- %s` e registre a nova com `brain.py decisao --substitui`." % rel))
    return probs


def checar_estrutura(cerebro: Path) -> List[Problema]:
    probs: List[Problema] = []
    for item in ("CLAUDE.md", "eu.md"):
        if not (cerebro / item).is_file():
            probs.append(Problema("erro", "estrutura", item, 0, "falta o arquivo %s na raiz do cérebro" % item))
    for pasta in ("decisoes", "referencias", "log", "memoria", "_sistema"):
        if not (cerebro / pasta).is_dir():
            probs.append(Problema("erro", "estrutura", pasta + "/", 0, "falta a pasta %s/" % pasta))
    if not (cerebro / "empresa").is_dir() and not (cerebro / "areas").is_dir():
        probs.append(Problema("erro", "estrutura", "empresa/", 0,
                              "falta a pasta empresa/ (ou areas/<empresa>/, quando são várias empresas)"))
    if not (cerebro / "MAPA.md").is_file():
        probs.append(Problema("aviso", "mapa", "MAPA.md", 0, "falta o MAPA.md: rode `brain.py mapa`"))
    return probs


def checar_conteudo_da_pasta(cerebro: Path) -> List[Problema]:
    """Repo de código dentro do cérebro é erro; arquivo pesado é aviso. Os dois moram ao lado, não dentro."""
    probs: List[Problema] = []
    limite = LIMITE_PESADO_MB * 1024 * 1024
    for raiz, dirs, arqs in os.walk(cerebro):
        pasta = Path(raiz)
        if pasta != cerebro and (".git" in dirs or ".git" in arqs):
            rel = rel_de(cerebro, pasta)
            probs.append(Problema("erro", "repo-dentro", rel + "/", 0,
                                  "há um repositório git dentro do cérebro. Código mora ao lado, em "
                                  "../Projetos/<prateleira>/%s, e o cérebro guarda só a nota-porta do projeto."
                                  % pasta.name))
            dirs[:] = []  # não desce no repo de outra pessoa
            continue
        dirs[:] = sorted(d for d in dirs if d not in PASTAS_IGNORADAS)
        for a in sorted(arqs):
            try:
                tamanho = (pasta / a).stat().st_size
            except OSError:
                continue
            if tamanho > limite:
                probs.append(Problema("aviso", "arquivo-pesado", rel_de(cerebro, pasta / a), 0,
                                      "arquivo de %.1f MB (o teto é %d MB). Pesado vai para ../Dados/ ou para a "
                                      "nuvem (Drive), e a nota guarda o caminho." % (tamanho / 1048576.0, LIMITE_PESADO_MB)))
    return probs


def checar_avisos_gerais(cerebro: Path, arquivos: List[Path]) -> List[Problema]:
    """Órfãs, nomes repetidos, propostas velhas, projetos parados e MAPA desatualizado."""
    probs: List[Problema] = []
    entradas: Dict[str, int] = {}
    nomes: Dict[str, List[str]] = {}
    hoje_ = hoje()
    infos = []
    for arq in arquivos:
        rel = rel_de(cerebro, arq)
        if eh_sistema(rel):
            continue
        try:
            texto = ler_texto(arq)
        except OSError:
            continue
        infos.append((rel, texto))
        if rel != "MAPA.md":
            proprio = rel.split("/")[-1][:-3].lower()
            for _, alvo in wikilinks(texto):
                chave = nfc(alvo).replace("\\", "/").split("/")[-1].lower()
                if chave.endswith(".md"):
                    chave = chave[:-3]
                if chave != proprio:
                    entradas[chave] = entradas.get(chave, 0) + 1
        if eh_nota(rel):
            nomes.setdefault(rel.split("/")[-1][:-3].lower(), []).append(rel)

    for rel, texto in infos:
        if not eh_nota(rel):
            continue
        campos, _, _, _ = separar_frontmatter(texto)
        campos = campos or {}
        nome = rel.split("/")[-1][:-3].lower()
        if rel != "eu.md" and entradas.get(nome, 0) == 0:
            probs.append(Problema("aviso", "orfa", rel, 0,
                                  "nota órfã: nenhuma outra nota liga para ela com [[%s]]" % rel.split("/")[-1][:-3]))
        criado = data_valida(campos.get("created", ""))
        if campos.get("status") == "proposta" and criado and (hoje_ - criado).days > DIAS_PROPOSTA_VELHA:
            probs.append(Problema("aviso", "proposta-velha", rel, 0,
                                  "proposta de %s (há %d dias) sem aceite nem veto" % (criado, (hoje_ - criado).days)))
        if campos.get("tipo") == "projeto" and campos.get("status") == "ativo":
            if not campos.get("proxima_acao", "").strip():
                probs.append(Problema("aviso", "projeto-sem-proxima", rel, 0,
                                      "projeto ativo sem `proxima_acao:` (qual é o próximo passo concreto?)"))
            revisado = data_valida(campos.get("revisado", ""))
            if revisado and (hoje_ - revisado).days > DIAS_PROJETO_PARADO:
                probs.append(Problema("aviso", "projeto-parado", rel, 0,
                                      "projeto ativo revisado em %s, há %d dias: ainda está ativo?"
                                      % (revisado, (hoje_ - revisado).days)))

    for nome, rels in sorted(nomes.items()):
        if len(rels) > 1:
            probs.append(Problema("aviso", "nome-repetido", rels[0], 0,
                                  "o nome «%s» existe em %d lugares (%s): [[%s]] fica ambíguo"
                                  % (nome, len(rels), ", ".join(rels), nome)))

    mapa = cerebro / "MAPA.md"
    if mapa.is_file() and ler_texto(mapa) != gerar_mapa_texto(cerebro):
        probs.append(Problema("aviso", "mapa", "MAPA.md", 0, "MAPA.md desatualizado: rode `brain.py mapa`"))
    return probs


def validar(cerebro: Path, rapido: bool = False) -> List[Problema]:
    """Valida o cérebro inteiro. `rapido` olha só o que mudou desde o último commit."""
    probs = checar_estrutura(cerebro)
    probs.extend(checar_conteudo_da_pasta(cerebro))
    arquivos = listar_md(cerebro)
    indice = indexar_nomes(cerebro)
    alvo = arquivos
    if rapido and eh_repo_git(cerebro) and tem_head(cerebro):
        mudados = git_mudados(cerebro)
        alvo = [a for a in arquivos if rel_de(cerebro, a) in mudados]
    for arq in alvo:
        rel = rel_de(cerebro, arq)
        try:
            texto = ler_texto(arq)
        except OSError as e:
            probs.append(Problema("erro", "leitura", rel, 0, "não consegui ler: %s" % e))
            continue
        probs.extend(validar_conteudo(rel, texto, indice))
    if eh_repo_git(cerebro):
        probs.extend(checar_so_acrescimo(cerebro))
        probs.extend(checar_decisoes_intactas(cerebro))
    if not rapido:
        probs.extend(checar_avisos_gerais(cerebro, arquivos))
    return probs


# --------------------------------------------------------------------------- mapa

def primeiro_paragrafo(corpo: str) -> str:
    texto = re.sub(r"<!--.*?-->", "", corpo, flags=re.S)
    buf: List[str] = []
    for linha in texto.split("\n"):
        l = linha.strip()
        if not l:
            if buf:
                break
            continue
        if l.startswith("#") or l.startswith("```") or l.startswith("---"):
            if buf:
                break
            continue
        l = re.sub(r"^(>\s*)+", "", l)
        l = re.sub(r"^[-*]\s+", "", l)
        buf.append(l)
    return " ".join(buf)


def limpar_descricao(texto: str, maximo: int = 160) -> str:
    t = RE_WIKILINK.sub(lambda m: m.group(1).split("|")[-1].strip(), texto)
    t = t.replace("**", "").replace("__", "")
    t = " ".join(t.split())
    if len(t) > maximo:
        t = t[: maximo - 1].rstrip() + "…"
    return t or "(sem descrição)"


def gerar_mapa_texto(cerebro: Path) -> str:
    notas = []
    for arq in listar_md(cerebro):
        rel = rel_de(cerebro, arq)
        if not eh_nota(rel):
            continue
        campos, _, corpo, _ = separar_frontmatter(ler_texto(arq))
        desc = (campos or {}).get("descricao") or primeiro_paragrafo(corpo)
        pasta = rel.rsplit("/", 1)[0] if "/" in rel else "(raiz)"
        nome = rel.split("/")[-1][:-3]
        notas.append((pasta, nome, rel, limpar_descricao(desc)))
    contagem: Dict[str, int] = {}
    for _, nome, _, _ in notas:
        contagem[nome.lower()] = contagem.get(nome.lower(), 0) + 1
    notas.sort(key=lambda n: (n[0] != "(raiz)", n[0].lower(), n[1].lower()))
    linhas = [
        "# MAPA",
        "",
        "> Índice gerado por `brain.py mapa`. Não edite à mão: rode o comando de novo.",
        "> Uma linha por nota: `[[nome]] · pasta · descrição`. O log fica em `log/`, um arquivo por mês.",
        "",
    ]
    for pasta, nome, rel, desc in notas:
        alvo = rel[:-3] if contagem[nome.lower()] > 1 else nome
        linhas.append("- [[%s]] · %s · %s" % (alvo, pasta, desc))
    if not notas:
        linhas.append("(nenhuma nota ainda)")
    return "\n".join(linhas) + "\n"


def gerar_mapa(cerebro: Path) -> Dict[str, object]:
    texto = gerar_mapa_texto(cerebro)
    caminho = cerebro / "MAPA.md"
    antes = ler_texto(caminho) if caminho.is_file() else None
    if antes != texto:
        gravar_texto(caminho, texto)
    n = sum(1 for l in texto.split("\n") if l.startswith("- [["))
    return {"ok": True, "arquivo": "MAPA.md", "notas": n, "mudou": antes != texto}


# --------------------------------------------------------------------------- escrita: log

def _agora(quando: Optional[str]) -> dt.datetime:
    if not quando:
        return dt.datetime.now().replace(second=0, microsecond=0)
    try:
        return dt.datetime.strptime(quando.strip(), "%Y-%m-%d %H:%M")
    except ValueError:
        raise ErroCerebro("--quando «%s» fora do formato \"AAAA-MM-DD HH:MM\"" % quando)


def _conferir_linha(rotulo: str, valor: str) -> str:
    v = str(valor).strip()
    if not v:
        raise ErroCerebro("a linha `%s` está vazia" % rotulo)
    if "\n" in v or "\r" in v:
        raise ErroCerebro("a linha `%s` tem quebra de linha; no log cada item é uma linha só "
                          "(repita a opção para mais de um item)" % rotulo)
    return v


def montar_entrada(quando: dt.datetime, assunto: str, tipo: str, itens: Sequence[Tuple[str, str]]) -> str:
    cab = "## [%s] %s · %s" % (quando.strftime("%Y-%m-%d %H:%M"), assunto, tipo)
    return "\n".join([cab] + ["- %s: %s" % (r, v) for r, v in itens]) + "\n"


def cabecalho_log(quando: dt.datetime) -> str:
    mes = quando.strftime("%Y-%m")
    return (
        "---\n"
        "tipo: nota\n"
        "created: %s\n"
        "status: ativo\n"
        "descricao: Log de %s. Só acréscimo, nunca editar entrada antiga.\n"
        "---\n\n"
        "# Log %s\n" % (quando.strftime("%Y-%m-%d"), mes, mes)
    )


def preparar_log(cerebro: Path, assunto: str, tipo: str, itens: Sequence[Tuple[str, str]],
                 quando: dt.datetime, extras: Iterable[str] = ()) -> Dict[str, object]:
    """Monta e valida a entrada, sem gravar. Levanta ErroCerebro se a entrada tem erro."""
    assunto = " ".join(str(assunto or "").split())
    if not assunto:
        raise ErroCerebro("falta --assunto (sobre o que é a entrada, em poucas palavras)")
    if "·" in assunto or "]" in assunto:
        raise ErroCerebro("o assunto não pode ter «·» nem «]»")
    if tipo not in TIPOS_LOG:
        raise ErroCerebro("tipo «%s» inválido; use um de: %s" % (tipo, ", ".join(TIPOS_LOG)))
    if not itens:
        raise ErroCerebro("a entrada precisa de pelo menos uma linha: --fiz, --decidi, --pendente ou --fonte")
    limpos = [(r, _conferir_linha(r, v)) for r, v in itens]
    entrada = montar_entrada(quando, assunto, tipo, limpos)
    rel = "log/%s.md" % quando.strftime("%Y-%m")
    caminho = cerebro / rel
    existe = caminho.is_file()
    atual = ler_texto(caminho) if existe else cabecalho_log(quando)
    separador = "" if atual.endswith("\n") else "\n"
    novo = atual + separador + "\n" + entrada
    inicio = len((atual + separador).split("\n"))  # 1ª linha da entrada nova (contando a linha em branco)

    indice = indexar_nomes(cerebro)
    probs = validar_conteudo(rel, novo, indice, extras)
    da_entrada = [p for p in probs if p.linha >= inicio]
    antigos = [p for p in probs if p.linha < inicio]
    if da_entrada:
        raise ErroCerebro("a entrada não passou na validação e nada foi gravado:\n" +
                          "\n".join("  " + p.texto() for p in da_entrada))
    return {"arquivo": rel, "caminho": caminho, "existe": existe, "atual": atual,
            "separador": separador, "entrada": entrada,
            "avisos": ["já existente no log (não é desta entrada): " + p.texto() for p in antigos]}


def gravar_log(prep: Dict[str, object]) -> None:
    caminho = prep["caminho"]
    assert isinstance(caminho, Path)
    if prep["existe"]:
        acrescentar_texto(caminho, str(prep["separador"]) + "\n" + str(prep["entrada"]))
    else:
        gravar_texto(caminho, str(prep["atual"]) + "\n" + str(prep["entrada"]))


def registrar_log(cerebro: Path, assunto: str, tipo: str, fiz: Sequence[str] = (), decidi: Sequence[str] = (),
                  pendente: Sequence[str] = (), fonte: Sequence[str] = (), simular: bool = False,
                  quando: Optional[str] = None) -> Dict[str, object]:
    itens = ([("fiz", v) for v in fiz] + [("decidi", v) for v in decidi] +
             [("pendente", v) for v in pendente] + [("fonte", v) for v in fonte])
    prep = preparar_log(cerebro, assunto, tipo, itens, _agora(quando))
    if not simular:
        gravar_log(prep)
    return {"ok": True, "arquivo": prep["arquivo"], "entrada": prep["entrada"],
            "simulado": simular, "avisos": prep["avisos"]}


# --------------------------------------------------------------------------- escrita: modelos

MODELO_DECISAO = """---
tipo: decisao
created: {{data}}
status: {{status}}
descricao: {{descricao}}
---

# {{titulo}}

## Contexto
{{contexto}}

## Decisão
{{decisao}}

## Consequências
{{consequencias}}

## Alternativas
{{alternativas}}
"""

MODELO_REFERENCIA = """---
tipo: referencia
created: {{data}}
status: {{status}}
fonte: {{fonte}}
descricao: {{descricao}}
---

# {{titulo}}

## Por que importa
{{por_que}}

## O que a fonte diz
{{resumo}}
"""


def ler_modelo(cerebro: Path, nome: str, padrao: str) -> str:
    arq = cerebro / "_sistema" / "modelos" / nome
    return ler_texto(arq) if arq.is_file() else padrao


def preencher(modelo: str, valores: Dict[str, str]) -> str:
    texto = modelo
    for chave, valor in valores.items():
        texto = texto.replace("{{%s}}" % chave, valor)
    sobra = re.findall(r"\{\{(\w+)\}\}", texto)
    if sobra:
        raise ErroCerebro("o modelo tem campo que o brain.py não preenche: %s" %
                          ", ".join("{{%s}}" % s for s in sorted(set(sobra))))
    return texto


def inserir_no_frontmatter(texto: str, linha: str) -> str:
    partes = texto.split("\n")
    if partes and partes[0].strip() == "---":
        for i in range(1, len(partes)):
            if partes[i].strip() == "---":
                partes.insert(i, linha)
                return "\n".join(partes)
    raise ErroCerebro("o modelo não tem frontmatter fechado com ---")


def _texto_bloco(valor: str, rotulo: str) -> str:
    v = str(valor or "").replace("\r\n", "\n").strip()
    if not v:
        raise ErroCerebro("falta --%s (sem informação, escreva «não discutido»)" % rotulo)
    return v


def _validar_ou_parar(rel: str, texto: str, cerebro: Path, extras: Iterable[str] = ()) -> None:
    probs = [p for p in validar_conteudo(rel, texto, indexar_nomes(cerebro), extras) if p.nivel == "erro"]
    if probs:
        raise ErroCerebro("%s não passou na validação e nada foi gravado:\n%s" %
                          (rel, "\n".join("  " + p.texto() for p in probs)))


def _assunto_padrao(titulo: str) -> str:
    a = " ".join(titulo.replace("·", "-").replace("]", ")").split())
    return a[:60].rstrip()


def criar_decisao(cerebro: Path, titulo: str, contexto: str, decisao: str, consequencias: str,
                  alternativas: str, substitui: Optional[str] = None, proposta: bool = False,
                  assunto: Optional[str] = None, quando: Optional[str] = None,
                  simular: bool = False) -> Dict[str, object]:
    titulo = " ".join(str(titulo or "").split())
    if not titulo:
        raise ErroCerebro("falta --titulo")
    agora = _agora(quando)
    slug = slugificar(titulo)
    if not slug:
        raise ErroCerebro("o título «%s» não gera um nome de arquivo (use letras ou números)" % titulo)
    nome = "%s-%s" % (agora.strftime("%Y-%m-%d"), slug)
    rel = "decisoes/%s.md" % nome
    if (cerebro / rel).exists():
        raise ErroCerebro("%s já existe. Decisão antiga não se edita: use outro título ou registre "
                          "a nova com --substitui %s" % (rel, nome))
    status = "proposta" if proposta else "ativo"
    texto_decisao = _texto_bloco(decisao, "decisao")
    descricao = limpar_descricao(texto_decisao.split("\n")[0])
    texto = preencher(ler_modelo(cerebro, "decisao.md", MODELO_DECISAO), {
        "titulo": titulo, "data": agora.strftime("%Y-%m-%d"), "status": status,
        "descricao": yaml_valor(descricao),
        "contexto": _texto_bloco(contexto, "contexto"), "decisao": texto_decisao,
        "consequencias": _texto_bloco(consequencias, "consequencias"),
        "alternativas": _texto_bloco(alternativas, "alternativas"),
    })
    alvo_sub = None
    if substitui:
        alvo_sub = str(substitui).strip().strip("[]").strip()
        if alvo_sub.lower().endswith(".md"):
            alvo_sub = alvo_sub[:-3]
        alvo_sub = alvo_sub.split("/")[-1]
        if not (cerebro / "decisoes" / (alvo_sub + ".md")).is_file():
            raise ErroCerebro("--substitui: não achei decisoes/%s.md" % alvo_sub)
        texto = inserir_no_frontmatter(texto, 'substitui: "[[%s]]"' % alvo_sub)
    if not texto.endswith("\n"):
        texto += "\n"
    _validar_ou_parar(rel, texto, cerebro)

    itens = [("decidi", "%s%s → [[%s]]" % ("proposta: " if proposta else "", descricao, nome))]
    if alvo_sub:
        itens.append(("decidi", "substitui [[%s]]" % alvo_sub))
    if proposta:
        itens.append(("pendente", "aceitar ou vetar a proposta [[%s]]" % nome))
    prep = preparar_log(cerebro, assunto or _assunto_padrao(titulo), "decisao", itens, agora, extras=[nome])
    if not simular:
        gravar_texto(cerebro / rel, texto)
        gravar_log(prep)
    return {"ok": True, "arquivo": rel, "nome": nome, "status": status, "log": prep["arquivo"],
            "entrada": prep["entrada"], "simulado": simular, "conteudo": texto if simular else None,
            "avisos": prep["avisos"]}


def criar_referencia(cerebro: Path, titulo: str, fonte: str, por_que: str, resumo: Optional[str] = None,
                     proposta: bool = False, assunto: Optional[str] = None, quando: Optional[str] = None,
                     simular: bool = False) -> Dict[str, object]:
    titulo = " ".join(str(titulo or "").split())
    if not titulo:
        raise ErroCerebro("falta --titulo")
    fonte = " ".join(str(fonte or "").split())
    if not fonte:
        raise ErroCerebro("falta --fonte (a URL ou o caminho do original em ../Dados/)")
    agora = _agora(quando)
    slug = slugificar(titulo)
    if not slug:
        raise ErroCerebro("o título «%s» não gera um nome de arquivo (use letras ou números)" % titulo)
    nome = "%s-%s" % (agora.strftime("%Y-%m-%d"), slug)
    rel = "referencias/%s.md" % nome
    if (cerebro / rel).exists():
        raise ErroCerebro("%s já existe: use outro título ou edite a nota existente" % rel)
    texto_por_que = _texto_bloco(por_que, "por-que")
    descricao = limpar_descricao(texto_por_que.split("\n")[0])
    texto = preencher(ler_modelo(cerebro, "referencia.md", MODELO_REFERENCIA), {
        "titulo": titulo, "data": agora.strftime("%Y-%m-%d"),
        "status": "proposta" if proposta else "ativo",
        "fonte": yaml_valor(fonte), "descricao": yaml_valor(descricao),
        "por_que": texto_por_que,
        "resumo": str(resumo).strip() if resumo and str(resumo).strip() else "Ainda não resumida.",
    })
    if not texto.endswith("\n"):
        texto += "\n"
    _validar_ou_parar(rel, texto, cerebro)
    itens = [("fiz", "ingeri %s → [[%s]]" % (titulo, nome)), ("fonte", fonte)]
    prep = preparar_log(cerebro, assunto or _assunto_padrao(titulo), "ingestao", itens, agora, extras=[nome])
    if not simular:
        gravar_texto(cerebro / rel, texto)
        gravar_log(prep)
    return {"ok": True, "arquivo": rel, "nome": nome, "log": prep["arquivo"], "entrada": prep["entrada"],
            "simulado": simular, "conteudo": texto if simular else None, "avisos": prep["avisos"]}


def guardar_memoria(cerebro: Path, titulo: str, texto: str, quando: Optional[str] = None,
                    simular: bool = False) -> Dict[str, object]:
    titulo = " ".join(str(titulo or "").split())
    if not titulo:
        raise ErroCerebro("falta --titulo")
    corpo = str(texto or "").replace("\r\n", "\n").strip()
    if not corpo:
        raise ErroCerebro("falta --texto")
    slug = slugificar(titulo)
    if not slug:
        raise ErroCerebro("o título «%s» não gera um nome de arquivo (use letras ou números)" % titulo)
    agora = _agora(quando)
    rel = "memoria/%s.md" % slug
    caminho = cerebro / rel
    bloco = "\n## %s\n%s\n" % (agora.strftime("%Y-%m-%d"), corpo)
    if caminho.is_file():
        atual = ler_texto(caminho)
        separador = "" if atual.endswith("\n") else "\n"
        novo = atual + separador + bloco
        criado = False
    else:
        novo = ("---\ntipo: memoria\ncreated: %s\nstatus: ativo\ndescricao: %s\n---\n\n# %s\n%s"
                % (agora.strftime("%Y-%m-%d"), yaml_valor(titulo), titulo, bloco))
        separador = ""
        criado = True
    _validar_ou_parar(rel, novo, cerebro)
    if not simular:
        if criado:
            gravar_texto(caminho, novo)
        else:
            acrescentar_texto(caminho, separador + bloco)
    return {"ok": True, "arquivo": rel, "criado": criado, "simulado": simular}


# --------------------------------------------------------------------------- busca

def buscar(cerebro: Path, termos: Sequence[str], maximo: int = 40) -> Dict[str, object]:
    normais = [normalizar_busca(t) for t in termos if str(t).strip()]
    if not normais:
        raise ErroCerebro("diga o que buscar: brain.py buscar <termos>")
    achados = []
    for arq in listar_md(cerebro):
        rel = rel_de(cerebro, arq)
        if rel == "MAPA.md" or eh_sistema(rel):
            continue
        try:
            linhas = ler_texto(arq).split("\n")
        except OSError:
            continue
        for n, linha in enumerate(linhas, 1):
            ln = normalizar_busca(linha)
            pontos = sum(1 for t in normais if t in ln)
            if pontos:
                trecho = omitir_segredos(linha.strip())
                if len(trecho) > 220:
                    trecho = trecho[:219] + "…"
                achados.append({"arquivo": rel, "linha": n, "termos": pontos, "trecho": trecho})
    achados.sort(key=lambda a: (-a["termos"], a["arquivo"], a["linha"]))
    return {"ok": True, "termos": list(termos), "total": len(achados), "resultados": achados[:maximo]}


# --------------------------------------------------------------------------- commit

def commit(cerebro: Path, mensagem: Optional[str] = None, push: bool = False) -> Dict[str, object]:
    if not eh_repo_git(cerebro):
        raise ErroCerebro("%s não é um repositório git. Rode `git init` nele (o instalar.py já faz isso)." % cerebro)
    erros = [p for p in validar(cerebro) if p.nivel == "erro"]
    if erros:
        lista = "\n".join("  " + p.texto() for p in erros[:15])
        mais = "\n  ... e mais %d" % (len(erros) - 15) if len(erros) > 15 else ""
        raise ErroCerebro("o cérebro tem %d erro(s) e nada foi commitado. Corrija e rode de novo "
                          "(detalhes: brain.py validar):\n%s%s" % (len(erros), lista, mais))
    prefixo = git(cerebro, "rev-parse", "--show-prefix").stdout.strip()
    permitidos = [prefixo + c for c in CAMINHOS_CEREBRO]

    def dentro(caminho: str) -> bool:
        return any(caminho == p or caminho.startswith(p + "/") for p in permitidos)

    preparados = git(cerebro, "diff", "--cached", "--name-only").stdout.splitlines()
    fora = [p for p in preparados if p.strip() and not dentro(nfc(p))]
    if fora:
        raise ErroCerebro("há arquivo preparado (staged) fora das pastas do cérebro: %s. "
                          "Tire com `git restore --staged <arquivo>` e rode de novo." % ", ".join(fora[:10]))
    caminhos = [c for c in CAMINHOS_CEREBRO
                if (cerebro / c).exists() or git(cerebro, "ls-files", "--", c).stdout.strip()]
    if caminhos:
        r = git(cerebro, "add", "--", *caminhos)
        if r.returncode != 0:
            raise ErroCerebro("o `git add` falhou: %s" % r.stderr.strip())
    mudados = [nfc(l) for l in git(cerebro, "diff", "--cached", "--name-only", "--relative").stdout.splitlines() if l.strip()]
    if not mudados:
        return {"ok": True, "commit": None, "arquivos": [], "mensagem": "nada para commitar", "push": None}
    if not mensagem:
        pastas = sorted({m.split("/")[0] for m in mudados})
        mensagem = "cerebro: atualiza %s" % ", ".join(pastas)
    r = git(cerebro, "commit", "-m", mensagem)
    if r.returncode != 0:
        raise ErroCerebro("o commit falhou: %s" % (r.stderr.strip() or r.stdout.strip()))
    hash_ = git(cerebro, "rev-parse", "--short", "HEAD").stdout.strip()
    resultado: Dict[str, object] = {"ok": True, "commit": hash_, "arquivos": mudados, "mensagem": mensagem, "push": None}
    if push:
        remotos = git(cerebro, "remote").stdout.split()
        if not remotos:
            resultado["push"] = "sem remoto configurado: o commit ficou só nesta máquina"
        else:
            upstream = git(cerebro, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
            if upstream.returncode == 0:
                r = git(cerebro, "push", timeout=300)
            else:
                remoto = "origin" if "origin" in remotos else remotos[0]
                r = git(cerebro, "push", "-u", remoto, "HEAD", timeout=300)
            if r.returncode != 0:
                raise ErroCerebro("o commit %s foi feito, mas o push falhou: %s" % (hash_, r.stderr.strip()))
            resultado["push"] = "ok"
    return resultado


# --------------------------------------------------------------------------- CLI

class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # mensagens de uso em português
        self.print_usage(sys.stderr)
        sys.stderr.write("brain.py: erro: %s\n" % message)
        sys.exit(2)


def _utf8_stdio() -> None:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def _parser() -> argparse.ArgumentParser:
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--cerebro", default=argparse.SUPPRESS, help="pasta do cérebro")
    comum.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="saída em JSON")

    p = _Parser(prog="brain.py", description="Núcleo do segundo cérebro (método Central).")
    p.add_argument("--cerebro", default=None, help="pasta do cérebro")
    p.add_argument("--json", action="store_true", default=False, help="saída em JSON")
    p.add_argument("--versao", action="version", version="brain.py " + VERSAO)
    sub = p.add_subparsers(dest="comando", metavar="<subcomando>", parser_class=_Parser)
    sub.required = True

    sub.add_parser("onde", parents=[comum], help="mostra onde está o cérebro")

    def com_entrada(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--entrada", help="arquivo JSON (ou - para stdin) com os campos; a linha de comando ganha")
        sp.add_argument("--simular", action="store_true", help="mostra o que faria, sem gravar")
        sp.add_argument("--quando", help='data e hora "AAAA-MM-DD HH:MM" (padrão: agora)')

    s = sub.add_parser("log", parents=[comum], help="acrescenta uma entrada no log do mês")
    s.add_argument("--assunto")
    s.add_argument("--tipo", default=None, help="|".join(TIPOS_LOG) + " (padrão: entrega)")
    for r in ROTULOS_LOG:
        s.add_argument("--" + r, action="append", default=None, help="linha `- %s:` (repita para várias)" % r)
    com_entrada(s)

    s = sub.add_parser("decisao", parents=[comum], help="registra uma decisão com o porquê")
    for campo in ("titulo", "contexto", "decisao", "consequencias", "alternativas", "substitui", "assunto"):
        s.add_argument("--" + campo)
    s.add_argument("--proposta", action="store_true", default=None, help="status proposta (a IA deduziu; falta o aceite)")
    com_entrada(s)

    s = sub.add_parser("referencia", parents=[comum], help="guarda uma fonte de fora em referencias/")
    for campo in ("titulo", "fonte", "resumo", "assunto"):
        s.add_argument("--" + campo)
    s.add_argument("--por-que", dest="por_que", help="por que essa fonte importa")
    s.add_argument("--proposta", action="store_true", default=None, help="status proposta")
    com_entrada(s)

    s = sub.add_parser("memoria", parents=[comum], help="guarda um fato que vale pra sempre em memoria/")
    s.add_argument("--titulo")
    s.add_argument("--texto")
    com_entrada(s)

    sub.add_parser("mapa", parents=[comum], help="regenera o MAPA.md")

    s = sub.add_parser("validar", parents=[comum], help="valida o cérebro (código 1 se houver erro)")
    s.add_argument("--rapido", action="store_true", help="só o que mudou desde o último commit")

    s = sub.add_parser("buscar", parents=[comum], help="procura termos e devolve arquivo:linha")
    s.add_argument("termos", nargs="+")
    s.add_argument("--max", type=int, default=40, help="máximo de resultados (padrão 40)")

    s = sub.add_parser("commit", parents=[comum], help="commita só as pastas do cérebro")
    s.add_argument("-m", "--mensagem")
    s.add_argument("--push", action="store_true", help="faz push depois do commit")
    return p


CAMPOS_ENTRADA = {
    "log": {"assunto", "tipo", "fiz", "decidi", "pendente", "fonte", "quando"},
    "decisao": {"titulo", "contexto", "decisao", "consequencias", "alternativas", "substitui", "assunto",
                "proposta", "quando"},
    "referencia": {"titulo", "fonte", "por_que", "resumo", "assunto", "proposta", "quando"},
    "memoria": {"titulo", "texto", "quando"},
}


def _aplicar_entrada(args: argparse.Namespace) -> None:
    origem = getattr(args, "entrada", None)
    if not origem:
        return
    try:
        bruto = sys.stdin.read() if origem == "-" else ler_texto(Path(origem))
        dados = json.loads(bruto)
    except (OSError, ValueError) as e:
        raise ErroCerebro("não consegui ler a --entrada %s como JSON: %s" % (origem, e))
    if not isinstance(dados, dict):
        raise ErroCerebro("a --entrada precisa ser um objeto JSON ({...})")
    validos = CAMPOS_ENTRADA[args.comando]
    desconhecidos = sorted(set(dados) - validos)
    if desconhecidos:
        raise ErroCerebro("campo(s) desconhecido(s) na --entrada: %s (válidos: %s)"
                          % (", ".join(desconhecidos), ", ".join(sorted(validos))))
    for chave, valor in dados.items():
        if getattr(args, chave, None) not in (None, []):
            continue  # a linha de comando ganha
        if chave in ROTULOS_LOG and args.comando == "log":
            valor = [valor] if isinstance(valor, str) else list(valor or [])
        setattr(args, chave, valor)


def _imprimir(dados: object, como_json: bool, texto: str) -> None:
    if como_json:
        print(json.dumps(dados, ensure_ascii=False, indent=2, default=str))
    else:
        print(texto)


def main(argv: Optional[Sequence[str]] = None) -> int:
    _utf8_stdio()
    args = _parser().parse_args(argv)
    como_json = bool(getattr(args, "json", False))
    try:
        _aplicar_entrada(args)
        cerebro, origem = achar_cerebro(getattr(args, "cerebro", None))
        cmd = args.comando

        if cmd == "onde":
            _imprimir({"ok": True, "cerebro": str(cerebro), "origem": origem}, como_json, str(cerebro))
            return 0

        if cmd == "log":
            r = registrar_log(cerebro, args.assunto or "", args.tipo or "entrega", args.fiz or [],
                              args.decidi or [], args.pendente or [], args.fonte or [],
                              simular=args.simular, quando=args.quando)
            acao = "Simulado (nada gravado)" if args.simular else "Gravado"
            _imprimir(r, como_json, "%s em %s:\n\n%s" % (acao, r["arquivo"], r["entrada"]) +
                      "".join("\naviso: %s" % a for a in r["avisos"]))  # type: ignore[union-attr]
            return 0

        if cmd == "decisao":
            r = criar_decisao(cerebro, args.titulo or "", args.contexto or "", args.decisao or "",
                              args.consequencias or "", args.alternativas or "", substitui=args.substitui,
                              proposta=bool(args.proposta), assunto=args.assunto, quando=args.quando,
                              simular=args.simular)
            acao = "Simulado (nada gravado)" if args.simular else "Decisão gravada"
            extra = ("\n\n" + str(r["conteudo"])) if args.simular else ""
            _imprimir(r, como_json, "%s: %s (status %s)\nEntrada em %s:\n\n%s%s"
                      % (acao, r["arquivo"], r["status"], r["log"], r["entrada"], extra))
            return 0

        if cmd == "referencia":
            r = criar_referencia(cerebro, args.titulo or "", args.fonte or "", args.por_que or "",
                                 resumo=args.resumo, proposta=bool(args.proposta), assunto=args.assunto,
                                 quando=args.quando, simular=args.simular)
            acao = "Simulado (nada gravado)" if args.simular else "Referência gravada"
            extra = ("\n\n" + str(r["conteudo"])) if args.simular else ""
            _imprimir(r, como_json, "%s: %s\nEntrada em %s:\n\n%s%s" % (acao, r["arquivo"], r["log"], r["entrada"], extra))
            return 0

        if cmd == "memoria":
            r = guardar_memoria(cerebro, args.titulo or "", args.texto or "", quando=args.quando, simular=args.simular)
            verbo = "criada" if r["criado"] else "acrescentada"
            prefixo = "Simulado (nada gravado): seria " if args.simular else "Memória "
            _imprimir(r, como_json, "%s%s: %s" % (prefixo, verbo, r["arquivo"]))
            return 0

        if cmd == "mapa":
            r = gerar_mapa(cerebro)
            _imprimir(r, como_json, "MAPA.md %s: %d nota(s)." % ("regenerado" if r["mudou"] else "já estava em dia", r["notas"]))
            return 0

        if cmd == "validar":
            probs = validar(cerebro, rapido=args.rapido)
            erros = [p for p in probs if p.nivel == "erro"]
            avisos = [p for p in probs if p.nivel == "aviso"]
            n_notas = len(listar_md(cerebro))
            resumo = "Resumo: %d erro(s), %d aviso(s) em %d arquivo(s) .md%s." % (
                len(erros), len(avisos), n_notas, " (rápido: só o que mudou)" if args.rapido else "")
            dados = {"ok": not erros, "cerebro": str(cerebro), "erros": len(erros), "avisos": len(avisos),
                     "arquivos": n_notas, "problemas": [asdict(p) for p in erros + avisos]}
            linhas = [p.texto() for p in erros + avisos] + [resumo]
            _imprimir(dados, como_json, "\n".join(linhas))
            return 1 if erros else 0

        if cmd == "buscar":
            r = buscar(cerebro, args.termos, maximo=args.max)
            res = r["resultados"]
            assert isinstance(res, list)
            if not res:
                texto = "Não achei nada no cérebro para: %s" % " ".join(args.termos)
            else:
                texto = "\n".join("%s:%d: %s" % (a["arquivo"], a["linha"], a["trecho"]) for a in res)
                texto += "\n(%d ocorrência(s); mostrando %d)" % (r["total"], len(res))
            _imprimir(r, como_json, texto)
            return 0

        if cmd == "commit":
            r = commit(cerebro, args.mensagem, push=args.push)
            if r["commit"] is None:
                texto = "Nada para commitar nas pastas do cérebro."
            else:
                texto = "Commit %s: %s (%d arquivo(s))" % (r["commit"], r["mensagem"], len(r["arquivos"]))  # type: ignore[arg-type]
                if r["push"]:
                    texto += "\nPush: %s" % r["push"]
            _imprimir(r, como_json, texto)
            return 0

        raise ErroCerebro("subcomando desconhecido: %s" % cmd)
    except ErroCerebro as e:
        sys.stderr.write("brain.py: erro: %s\n" % e)
        if como_json:
            print(json.dumps({"ok": False, "erro": str(e)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
