# -*- coding: utf-8 -*-
"""Testes do instalar.py: ponta a ponta com --sim --home <tmp>. Nada é agendado de verdade."""

import json
import unittest
from pathlib import Path

from apoio import KIT, SISTEMA, Temporario, git, n_commits

import instalar  # noqa: E402  (o apoio já pôs sistema/ no sys.path)

SKILLS = sorted(p.name for p in (KIT / "skills").iterdir() if (p / "SKILL.md").is_file())


class TestInstalar(Temporario):
    def instalar(self, *extra: str):
        self.destino = self.tmp / "meu-cerebro"
        args = ["--sim", "--destino", str(self.destino), "--home", str(self.home), "--sem-sincronia"] + list(extra)
        return self.rodar_script(SISTEMA / "instalar.py", args)

    def test_ponta_a_ponta(self):
        r = self.instalar("--empresas", "1", "--nome-empresa", "Loja Exemplo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.destino
        # árvore do cérebro
        for item in ("CLAUDE.md", "eu.md", "MAPA.md", ".gitignore", ".obsidian/app.json",
                     "empresa/empresa.md", "empresa/clientes", "empresa/produtos", "empresa/processos",
                     "empresa/projetos", "decisoes", "referencias", "log", "memoria",
                     "_sistema/brain.py", "_sistema/sincronizar.py", "_sistema/modelos/decisao.md",
                     "_sistema/modelos/referencia.md", "_sistema/modelos/nota.md"):
            self.assertTrue((d / item).exists(), item)
        self.assertIn("# Loja Exemplo", (d / "empresa" / "empresa.md").read_text(encoding="utf-8"))
        # Projetos/, Dados/ e Privado/ ao lado, fora do cérebro (e fora do git dele)
        for vizinha in ("Projetos", "Dados", "Privado"):
            self.assertTrue((self.tmp / vizinha / "LEIAME.md").is_file(), vizinha)
        self.assertFalse((d / "Projetos").exists())
        # Projetos/ não ganha CLAUDE.md: todo repositório lá dentro herdaria ele
        self.assertFalse((self.tmp / "Projetos" / "CLAUDE.md").exists())
        self.assertIn("prateleiras", (self.tmp / "Projetos" / "LEIAME.md").read_text(encoding="utf-8"))
        # o guia de bolso vem no cérebro e entra no primeiro commit
        self.assertTrue((d / "COMECE-AQUI.md").is_file())
        self.assertIn("COMECE-AQUI.md", git(d, "ls-files").stdout)
        for modelo in ("retomada", "marca", "persona", "formato"):
            self.assertTrue((d / "_sistema" / "modelos" / (modelo + ".md")).is_file(), modelo)
        # skills copiadas
        instaladas = sorted(p.name for p in (self.home / ".claude" / "skills").iterdir())
        self.assertEqual(instaladas, SKILLS)
        self.assertEqual(len(instaladas), 6)
        # config gravada
        cfg = json.loads((self.home / ".segundo-cerebro.json").read_text(encoding="utf-8"))
        self.assertEqual(Path(cfg["cerebro"]), d.resolve())
        # git com 1 commit, na main, árvore limpa
        self.assertEqual(n_commits(d), 1)
        self.assertEqual(git(d, "symbolic-ref", "--short", "HEAD").stdout.strip(), "main")
        self.assertEqual(git(d, "status", "--porcelain").stdout.strip(), "")
        # validar passa, pela cópia instalada do brain.py, achando o cérebro pela config da home
        v = self.rodar_script(d / "_sistema" / "brain.py", ["validar"], cwd=self.tmp)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("Resumo: 0 erro(s)", v.stdout)

    def test_recusa_pasta_nao_vazia(self):
        destino = self.tmp / "meu-cerebro"
        destino.mkdir()
        (destino / "algo.txt").write_text("meu", encoding="utf-8")
        r = self.instalar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("não está vazia", r.stderr)
        self.assertEqual(sorted(p.name for p in destino.iterdir()), ["algo.txt"])
        self.assertFalse((self.home / ".segundo-cerebro.json").exists())

    def test_projetos_que_ja_existe_fica_intocado(self):
        meu = self.tmp / "Projetos" / "apps" / "meu-app"
        meu.mkdir(parents=True)
        (meu / "CLAUDE.md").write_text("meu repo", encoding="utf-8")
        r = self.instalar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((meu / "CLAUDE.md").read_text(encoding="utf-8"), "meu repo")
        self.assertFalse((self.tmp / "Projetos" / "LEIAME.md").exists())
        self.assertTrue((self.tmp / "Dados" / "LEIAME.md").is_file())

    def test_backup_de_skill_existente(self):
        antiga = self.home / ".claude" / "skills" / "close"
        antiga.mkdir(parents=True)
        (antiga / "SKILL.md").write_text("minha versão", encoding="utf-8")
        r = self.instalar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        backups = list((self.home / ".claude" / "skills-backup").glob("*/close/SKILL.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), "minha versão")
        self.assertNotEqual((antiga / "SKILL.md").read_text(encoding="utf-8"), "minha versão")

    def test_config_anterior_ganha_backup(self):
        (self.home / ".segundo-cerebro.json").write_text('{"cerebro": "/outro/lugar"}', encoding="utf-8")
        r = self.instalar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(list(self.home.glob(".segundo-cerebro.json.bak-*"))), 1)

    def test_sem_skills(self):
        r = self.instalar("--sem-skills")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.home / ".claude" / "skills").exists())

    def test_duas_empresas_viram_areas(self):
        r = self.instalar("--empresas", "2", "--nome-empresa", "Loja Exemplo", "--nome-empresa", "Café da Praça")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.destino
        self.assertFalse((d / "empresa").exists())
        for slug in ("loja-exemplo", "cafe-da-praca"):
            self.assertTrue((d / "areas" / slug / (slug + ".md")).is_file())
            for sub in ("clientes", "produtos", "processos", "projetos"):
                self.assertTrue((d / "areas" / slug / sub / "README.md").is_file())
        eu = (d / "eu.md").read_text(encoding="utf-8")
        self.assertIn("[[loja-exemplo]], [[cafe-da-praca]]", eu)
        self.assertIn("areas/<empresa>/", (d / "CLAUDE.md").read_text(encoding="utf-8"))
        v = self.rodar_script(d / "_sistema" / "brain.py", ["--cerebro", str(d), "validar"])
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)

    def test_sim_sem_agendar_so_imprime_o_comando(self):
        self.destino = self.tmp / "meu-cerebro"
        r = self.rodar_script(SISTEMA / "instalar.py", ["--sim", "--destino", str(self.destino),
                                                        "--home", str(self.home)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("sincronia não agendada (--sim sem --agendar)", r.stdout)
        self.assertFalse((self.home / "Library" / "LaunchAgents").exists())


class TestComandoAgendamento(unittest.TestCase):
    """Só a geração do comando: nunca executa launchctl, schtasks nem crontab."""

    cerebro = Path("/x/meu cerebro")
    home = Path("/x/home")

    def test_macos(self):
        info = instalar.comando_agendamento("Darwin", "/usr/bin/python3", self.cerebro, self.home)
        self.assertEqual(info["comando"][:3], ["launchctl", "load", "-w"])
        self.assertTrue(str(info["arquivo"]).endswith("com.segundo-cerebro.sincronizar.plist"))
        self.assertIn("<integer>1800</integer>", info["conteudo"])
        self.assertIn("sincronizar.py", info["conteudo"])

    def test_windows(self):
        info = instalar.comando_agendamento("Windows", r"C:\Python\python.exe", self.cerebro, self.home)
        self.assertEqual(info["comando"][:5], ["schtasks", "/Create", "/SC", "MINUTE", "/MO"])
        self.assertIn("/TN", info["comando"])
        self.assertIn("sincronizar.py", info["texto"])

    def test_linux(self):
        info = instalar.comando_agendamento("Linux", "/usr/bin/python3", self.cerebro, self.home)
        self.assertTrue(info["linha_cron"].startswith("*/30 * * * * "))
        self.assertIn("crontab -", info["texto"])


if __name__ == "__main__":
    unittest.main()
