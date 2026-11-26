# -*- coding: utf-8 -*-
"""As 6 skills: frontmatter válido, description bilíngue e a forma certa de achar o brain.py."""

import unittest

from apoio import KIT, brain

NOMES = ("close", "decide", "ingest", "ask", "remember", "review-brain")
COMANDO = {"close": "log", "decide": "decisao", "ingest": "referencia", "ask": "buscar",
           "remember": "memoria", "review-brain": "validar"}


class TestSkills(unittest.TestCase):
    def test_existem_as_6(self):
        achadas = sorted(p.name for p in (KIT / "skills").iterdir() if (p / "SKILL.md").is_file())
        self.assertEqual(achadas, sorted(NOMES))

    def test_cada_skill(self):
        for nome in NOMES:
            with self.subTest(skill=nome):
                texto = (KIT / "skills" / nome / "SKILL.md").read_text(encoding="utf-8")
                campos, _, corpo, erro = brain.separar_frontmatter(texto)
                self.assertIsNone(erro)
                self.assertEqual(campos["name"], nome)
                desc = campos["description"]
                self.assertLessEqual(len(desc), 1024, "description acima do limite do Claude Code")
                self.assertIn("Use quando", desc)       # gatilhos em português
                self.assertIn("Use when", desc)         # gatilhos em inglês
                self.assertIn("Não use", desc)          # quando não usar
                self.assertIn(".segundo-cerebro.json", corpo)
                self.assertIn("_sistema/brain.py", corpo)
                self.assertIn("python3", corpo)
                self.assertIn("no Windows, `python`", corpo)
                self.assertIn(COMANDO[nome], corpo)
                self.assertNotIn("python3 -c", corpo)   # o SPEC proíbe achar o brain.py por one-liner


if __name__ == "__main__":
    unittest.main()
