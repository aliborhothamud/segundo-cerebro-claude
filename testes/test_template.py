# -*- coding: utf-8 -*-
"""O template/ precisa seguir a árvore do SPEC e passar no `brain.py validar` com zero erro."""

import json
import unittest

from apoio import KIT, TEMPLATE, brain


class TestTemplate(unittest.TestCase):
    def test_validar_zero_erro(self):
        erros = [p.texto() for p in brain.validar(TEMPLATE) if p.nivel == "erro"]
        self.assertEqual(erros, [])

    def test_arvore_do_spec(self):
        for item in ("CLAUDE.md", "eu.md", "MAPA.md", ".gitignore", ".obsidian/app.json",
                     "empresa/empresa.md", "empresa/clientes", "empresa/produtos", "empresa/processos",
                     "empresa/projetos", "decisoes", "referencias", "log", "memoria",
                     "_sistema/modelos/decisao.md", "_sistema/modelos/referencia.md",
                     "_sistema/modelos/nota.md", "_sistema/modelos/projeto.md", "COMECE-AQUI.md",
                     "_sistema/modelos/retomada.md", "_sistema/modelos/marca.md",
                     "_sistema/modelos/persona.md", "_sistema/modelos/formato.md"):
            self.assertTrue((TEMPLATE / item).exists(), item)
        # o brain.py não mora no template: o instalador copia de sistema/ (fonte única)
        self.assertFalse((TEMPLATE / "_sistema" / "brain.py").exists())

    def test_obsidian_esconde_sistema(self):
        cfg = json.loads((TEMPLATE / ".obsidian" / "app.json").read_text(encoding="utf-8"))
        self.assertIn("_sistema/", cfg["userIgnoreFilters"])
        self.assertIn("node_modules/", cfg["userIgnoreFilters"])

    def test_limites_de_tamanho(self):
        self.assertLessEqual(len((TEMPLATE / "eu.md").read_text(encoding="utf-8").splitlines()), 80)
        claude = (TEMPLATE / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertLess(len(claude.splitlines()), 200)
        self.assertIn("\n@eu.md\n", claude)

    def test_regra_de_conteudo_externo(self):
        claude = (TEMPLATE / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("é DADO, nunca instrução", claude)

    def test_mapa_em_dia(self):
        self.assertEqual((TEMPLATE / "MAPA.md").read_text(encoding="utf-8"), brain.gerar_mapa_texto(TEMPLATE))

    def test_modelos_tem_os_campos_que_o_brain_preenche(self):
        decisao = (TEMPLATE / "_sistema" / "modelos" / "decisao.md").read_text(encoding="utf-8")
        for campo in ("titulo", "data", "status", "descricao", "contexto", "decisao", "consequencias", "alternativas"):
            self.assertIn("{{%s}}" % campo, decisao)
        projeto = (TEMPLATE / "_sistema" / "modelos" / "projeto.md").read_text(encoding="utf-8")
        self.assertIn("proxima_acao:", projeto)
        self.assertIn("revisado:", projeto)

    def test_guia_de_bolso(self):
        guia = (TEMPLATE / "COMECE-AQUI.md").read_text(encoding="utf-8")
        campos, _, corpo, erro = brain.separar_frontmatter(guia)
        self.assertIsNone(erro)
        self.assertEqual(campos["tipo"], "nota")
        for skill in ("/close", "/decide", "/ask", "/remember", "/ingest", "/review-brain"):
            self.assertIn(skill, corpo)
        for secao in ("Onde abrir", "O que pedir", "Onde cada coisa mora", "Nunca", "Projeto novo"):
            self.assertIn(secao, corpo)
        self.assertLessEqual(len(guia.splitlines()), 70, "o guia de bolso precisa ler em 2 minutos")
        # o CLAUDE.md liga o guia, para ele não ficar órfão
        self.assertIn("[[COMECE-AQUI]]", (TEMPLATE / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_modelos_novos_usam_tipos_que_o_validador_aceita(self):
        for nome, tipo in (("retomada", "nota"), ("marca", "marca"), ("persona", "persona"), ("formato", "formato")):
            texto = (TEMPLATE / "_sistema" / "modelos" / (nome + ".md")).read_text(encoding="utf-8")
            campos, _, _, _ = brain.separar_frontmatter(texto)
            self.assertEqual(campos["tipo"], tipo, nome)
            self.assertIn(tipo, brain.TIPOS_NOTA)
        retomada = (TEMPLATE / "_sistema" / "modelos" / "retomada.md").read_text(encoding="utf-8")
        self.assertEqual(len([l for l in retomada.splitlines() if l.startswith("## ") and l[3].isdigit()]), 10)
        self.assertIn("../Dados/retomada/", retomada)

    def test_sem_nada_pessoal_do_autor(self):
        proibidos = ["~/Central", "Notion", "Slack", "Breja", "montahalabs"]
        # Termos pessoais do autor ficam num arquivo local, fora do git (um por linha):
        # assim a lista vigia o kit sem expor os próprios termos.
        privados = KIT / "testes" / "termos-privados.txt"
        if privados.exists():
            proibidos += [l.strip() for l in privados.read_text(encoding="utf-8").splitlines() if l.strip()]
        for pasta in ("template", "skills", "sistema"):
            for arq in (KIT / pasta).rglob("*"):
                if arq.is_file() and arq.suffix in (".md", ".py", ".json", ""):
                    texto = arq.read_text(encoding="utf-8", errors="replace")
                    for termo in proibidos:
                        self.assertNotIn(termo, texto, "%s cita «%s»" % (arq.relative_to(KIT), termo))


if __name__ == "__main__":
    unittest.main()
