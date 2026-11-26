# -*- coding: utf-8 -*-
"""Testes do sincronizar.py com um remoto local (repositório bare numa pasta temporária, sem rede)."""

import unittest

from apoio import CerebroTeste, git


class TestSincronizar(CerebroTeste):
    def sinc(self):
        return self.rodar_script(self.cerebro / "_sistema" / "sincronizar.py", ["--cerebro", str(self.cerebro)])

    def com_remoto(self):
        self.com_git()
        self.remoto = self.tmp / "remoto.git"
        git(self.tmp, "init", "--bare", "-q", "--initial-branch=main", str(self.remoto))
        git(self.cerebro, "remote", "add", "origin", str(self.remoto))
        git(self.cerebro, "push", "-q", "-u", "origin", "main")

    def test_sem_remoto_sai_quieto(self):
        self.com_git()
        r = self.sinc()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sem remoto", r.stdout)

    def test_sem_git_e_erro(self):
        r = self.sinc()
        self.assertEqual(r.returncode, 1)
        self.assertIn("não é um repositório git", r.stderr)

    def test_commita_so_log_e_memoria_e_envia(self):
        self.com_remoto()
        self.brain("log", "--assunto", "a", "--fiz", "b", "--quando", "2026-11-10 09:00")
        self.brain("memoria", "--titulo", "fato", "--texto", "algo", "--quando", "2026-11-10 09:00")
        self.escrever("empresa/nota-nova.md", "fica de fora da sincronia\n")
        r = self.sinc()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        enviados = git(self.remoto, "show", "--name-only", "--format=", "main").stdout.split()
        self.assertEqual(sorted(enviados), ["log/2026-11.md", "memoria/fato.md"])
        self.assertIn("?? empresa/nota-nova.md", git(self.cerebro, "status", "--porcelain").stdout)

    def test_traz_o_que_veio_de_outra_maquina(self):
        self.com_remoto()
        outra = self.tmp / "outra"
        git(self.tmp, "clone", "-q", str(self.remoto), str(outra))
        (outra / "memoria" / "de-la.md").write_text(
            "---\ntipo: memoria\ncreated: 2026-11-10\nstatus: ativo\n---\n\n# De lá\n", encoding="utf-8")
        git(outra, "add", "memoria/de-la.md")
        git(outra, "commit", "-q", "-m", "outra maquina")
        git(outra, "push", "-q")
        self.brain("log", "--assunto", "a", "--fiz", "b", "--quando", "2026-11-10 09:00")
        r = self.sinc()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.cerebro / "memoria" / "de-la.md").is_file())
        self.assertEqual(git(self.cerebro, "rev-parse", "HEAD").stdout, git(self.remoto, "rev-parse", "main").stdout)

    def test_segredo_barra_o_commit(self):
        self.com_remoto()
        self.escrever("memoria/x.md", "---\ntipo: memoria\ncreated: 2026-11-10\nstatus: ativo\n---\n\n"
                      "token ghp_abcdefghijklmnopqrstuvwxyz0123\n")
        r = self.sinc()
        self.assertEqual(r.returncode, 1)
        self.assertIn("nada foi commitado", r.stderr)
        self.assertEqual(git(self.cerebro, "rev-list", "--count", "HEAD").stdout.strip(), "1")

    def test_outra_branch_pula(self):
        self.com_remoto()
        git(self.cerebro, "checkout", "-q", "-b", "experimento")
        r = self.sinc()
        self.assertEqual(r.returncode, 3)
        self.assertIn("só roda na «main»", r.stderr)

    def test_primeiro_push_sem_upstream(self):
        self.com_git()
        remoto = self.tmp / "vazio.git"
        git(self.tmp, "init", "--bare", "-q", "--initial-branch=main", str(remoto))
        git(self.cerebro, "remote", "add", "origin", str(remoto))
        r = self.sinc()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("enviado pela primeira vez", r.stdout)
        self.assertEqual(git(self.cerebro, "rev-parse", "HEAD").stdout, git(remoto, "rev-parse", "main").stdout)

    def test_nunca_forca(self):
        self.com_remoto()
        # o remoto ganhou um commit que conflita com o log local
        outra = self.tmp / "outra"
        git(self.tmp, "clone", "-q", str(self.remoto), str(outra))
        (outra / "log").mkdir(exist_ok=True)
        (outra / "log" / "2026-11.md").write_text("# Log\n\n## [2026-11-10 08:00] la · nota\n- fiz: la\n", encoding="utf-8")
        git(outra, "add", "log/2026-11.md")
        git(outra, "commit", "-q", "-m", "la")
        git(outra, "push", "-q")
        remoto_antes = git(self.remoto, "rev-parse", "main").stdout
        self.escrever("log/2026-11.md", "# Log\n\n## [2026-11-10 09:00] aqui · nota\n- fiz: aqui\n")
        r = self.sinc()
        self.assertEqual(r.returncode, 1)
        self.assertIn("nada foi forçado", r.stderr)
        self.assertEqual(git(self.remoto, "rev-parse", "main").stdout, remoto_antes)
        self.assertFalse((self.cerebro / ".git" / "rebase-merge").exists())


if __name__ == "__main__":
    unittest.main()
