"""Testes do scripts/conferir_tamanho.py sobre pastas sinteticas.

Rodar: python -m unittest discover scripts/tests
"""

import io
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import conferir_tamanho  # noqa: E402

LIMITE = conferir_tamanho.LIMITE_BYTES


class ConferirTamanhoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.raiz, ignore_errors=True)

    def arquivo(self, rel, tamanho):
        caminho = os.path.join(self.raiz, *rel.split("/"))
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8", newline="\n") as f:
            f.write("a" * tamanho)

    def rodar(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            codigo = conferir_tamanho.main([self.raiz])
        return codigo, saida.getvalue()

    def test_texto_de_skill_no_limite_passa(self):
        self.arquivo("task-plan/SKILL.md", LIMITE)
        self.arquivo("task-plan/tipos/fix.md", LIMITE)
        self.assertEqual(self.rodar(), (0, "conferir_tamanho: ok\n"))

    def test_skill_e_arquivo_auxiliar_acima_do_limite_sao_apontados(self):
        self.arquivo("task-plan/SKILL.md", LIMITE + 1)
        self.arquivo("task-comum/regras.md", LIMITE + 10)
        codigo, saida = self.rodar()
        self.assertEqual(codigo, 1)
        self.assertIn("task-plan/SKILL.md: %d bytes" % (LIMITE + 1), saida)
        self.assertIn("task-comum/regras.md: %d bytes" % (LIMITE + 10), saida)
        self.assertIn("conferir_tamanho: 2 arquivos acima de", saida)

    def test_codigo_testes_e_arquivos_fora_das_skills_nao_contam(self):
        for rel in ("task-comum/conferir_nota.py", "task-build/tests/caso.md", "README.md",
                    "scripts/metricas.py", "task-plan/licencas/LICENSE-pstack"):
            self.arquivo(rel, LIMITE * 2)
        self.assertEqual(self.rodar(), (0, "conferir_tamanho: ok\n"))


if __name__ == "__main__":
    unittest.main()
