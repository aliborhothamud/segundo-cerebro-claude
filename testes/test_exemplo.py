# -*- coding: utf-8 -*-
"""O cérebro de exemplo (exemplo/) precisa passar no `brain.py validar` com zero erro."""

import unittest

from apoio import KIT, brain

EXEMPLO = KIT / "exemplo"


@unittest.skipUnless((EXEMPLO / "CLAUDE.md").is_file(), "exemplo/ ainda não existe neste checkout")
class TestExemplo(unittest.TestCase):
    def test_validar_zero_erro(self):
        erros = [p.texto() for p in brain.validar(EXEMPLO) if p.nivel == "erro"]
        self.assertEqual(erros, [], "\n".join(erros))

    def test_mapa_em_dia(self):
        self.assertEqual((EXEMPLO / "MAPA.md").read_text(encoding="utf-8"), brain.gerar_mapa_texto(EXEMPLO),
                         "rode: python3 sistema/brain.py --cerebro exemplo mapa")


if __name__ == "__main__":
    unittest.main()
