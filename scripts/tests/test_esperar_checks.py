"""Testes do task-comum/esperar_checks.py com um `gh` falso.

Rodar: python -m unittest discover scripts/tests
O `gh` falso responde, na ordem, uma lista de respostas gravada num arquivo JSON.
"""

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "task-comum")))

import esperar_checks  # noqa: E402

GH_FALSO = r'''
import json, sys
roteiro = sys.argv[1]
dados = json.load(open(roteiro, encoding="utf-8"))
if sys.argv[3] == "view":
    n = dados["chamadas_view"]
    head = dados["heads"][min(n, len(dados["heads"]) - 1)]
    resposta = head if isinstance(head, dict) else {"codigo": 0, "stdout": head + "\n"}
    dados["chamadas_view"] = n + 1
else:
    chamadas = dados["chamadas"]
    resposta = dados["respostas"][min(chamadas, len(dados["respostas"]) - 1)]
    dados["chamadas"] = chamadas + 1
dados["args"].append(sys.argv[2:])
json.dump(dados, open(roteiro, "w", encoding="utf-8"))
sys.stdout.write(resposta.get("stdout", ""))
sys.stderr.write(resposta.get("stderr", ""))
sys.exit(resposta["codigo"])
'''

SEM_CHECKS = {"codigo": 1, "stdout": "no checks reported on the 'minha-branch' branch\n"}
PENDENTE = {"codigo": 8, "stdout": json.dumps([{"name": "testes", "state": "PENDING", "bucket": "pending"}])}
VERDE = {"codigo": 0, "stdout": json.dumps([{"name": "testes", "state": "SUCCESS", "bucket": "pass"}])}
SEM_LOGIN = {"codigo": 4, "stderr": "To get started with GitHub CLI, please run:  gh auth login\n"}


class EsperarChecksTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.gh = os.path.join(self.pasta, "gh_falso.py")
        with open(self.gh, "w", encoding="utf-8") as f:
            f.write(GH_FALSO)
        self.roteiro = os.path.join(self.pasta, "roteiro.json")

    def tearDown(self):
        shutil.rmtree(self.pasta, ignore_errors=True)

    def rodar(self, respostas, maximo=600, intervalo=15, heads=("novo",), sha=None):
        with open(self.roteiro, "w", encoding="utf-8") as f:
            json.dump({"chamadas": 0, "chamadas_view": 0, "args": [], "respostas": respostas,
                       "heads": list(heads)}, f)
        relogio = {"agora": 0.0}
        saida = io.StringIO()
        with redirect_stdout(saida):
            codigo = esperar_checks.esperar(
                "12", maximo=maximo, intervalo=intervalo, sha=sha,
                gh=[sys.executable, "-I", self.gh, self.roteiro],
                agora=lambda: relogio["agora"],
                dormir=lambda s: relogio.__setitem__("agora", relogio["agora"] + s))
        with open(self.roteiro, encoding="utf-8") as f:
            dados = json.load(f)
        return codigo, saida.getvalue(), dados["chamadas"], relogio["agora"], dados["args"]

    def test_checks_ja_registrados_saem_na_hora(self):
        codigo, saida, chamadas, tempo, args = self.rodar([VERDE])
        self.assertEqual((codigo, chamadas, tempo), (0, 1, 0))
        self.assertIn("esperar_checks: 1 checks registrados", saida)
        self.assertEqual(args[0][:3], ["pr", "checks", "12"])

    def test_sem_checks_espera_ate_aparecerem(self):
        codigo, saida, chamadas, tempo, _ = self.rodar([SEM_CHECKS, SEM_CHECKS, PENDENTE])
        self.assertEqual((codigo, chamadas, tempo), (0, 3, 30))
        self.assertIn("esperar_checks: 1 checks registrados", saida)

    def test_sem_checks_ate_o_prazo_nao_e_verde(self):
        codigo, saida, chamadas, tempo, _ = self.rodar([SEM_CHECKS], maximo=600, intervalo=15)
        self.assertEqual(codigo, 3)
        self.assertEqual(tempo, 600)
        self.assertEqual(chamadas, 41)
        self.assertIn("esperar_checks: nenhum check em 600 s", saida)

    def test_com_sha_checks_do_commit_anterior_nao_contam(self):
        codigo, saida, _, tempo, _ = self.rodar([VERDE], heads=("antigo", "antigo", "novo"), sha="novo")
        self.assertEqual((codigo, tempo), (0, 30))
        self.assertIn("esperar_checks: 1 checks registrados", saida)

    def test_com_sha_pr_que_nao_chega_ao_commit_novo_esgota_o_prazo(self):
        codigo, saida, _, _, _ = self.rodar([VERDE], maximo=60, heads=("antigo",), sha="novo")
        self.assertEqual(codigo, 3)
        self.assertIn("esperar_checks: nenhum check em 60 s", saida)

    def test_com_sha_erro_do_gh_ao_ler_o_pr_para_na_hora(self):
        codigo, saida, _, tempo, _ = self.rodar([VERDE], heads=(SEM_LOGIN,), sha="novo")
        self.assertEqual((codigo, tempo), (2, 0))
        self.assertIn("gh auth login", saida)

    def test_sha_abreviado_casa_com_o_head_completo(self):
        codigo, _, _, tempo, _ = self.rodar([VERDE], heads=("237c22fbc16b9a27",), sha="237c22f")
        self.assertEqual((codigo, tempo), (0, 0))

    def test_com_sha_pr_view_sem_head_e_erro_nao_espera(self):
        codigo, saida, _, tempo, _ = self.rodar([VERDE], heads=({"codigo": 0, "stdout": ""},), sha="abc1234")
        self.assertEqual((codigo, tempo), (2, 0))
        self.assertIn("gh pr view sem headRefOid", saida)

    def test_sha_que_nao_e_hexadecimal_ou_e_curto_e_erro_de_uso(self):
        for valor in ("HEAD", "a", "abc12", "237c22g"):
            with self.subTest(sha=valor), redirect_stderr(io.StringIO()) as erro:
                # sem a validacao, main chamaria o gh real: o mock faz o teste falhar na hora
                with mock.patch.object(esperar_checks, "esperar", side_effect=AssertionError("validacao nao barrou")),                         self.assertRaises(SystemExit) as saida:
                    esperar_checks.main(["12", "--sha", valor])
                self.assertEqual(saida.exception.code, 2)
                self.assertIn("7 a 40 digitos hexadecimais", erro.getvalue())

    def test_sha_em_maiusculas_ou_com_espaco_e_normalizado(self):
        self.assertEqual(esperar_checks.sha_valido(" 237C22F "), "237c22f")

    def test_erro_do_gh_para_na_hora_com_a_mensagem(self):
        codigo, saida, chamadas, _, _ = self.rodar([SEM_LOGIN])
        self.assertEqual((codigo, chamadas), (2, 1))
        self.assertIn("gh auth login", saida)

    def test_codigo_1_sem_lista_de_checks_e_erro_nao_espera(self):
        fora_do_repo = {"codigo": 1, "stderr": "failed to run git: fatal: not a git repository\n"}
        codigo, saida, chamadas, _, _ = self.rodar([fora_do_repo])
        self.assertEqual((codigo, chamadas), (2, 1))
        self.assertIn("not a git repository", saida)

    def test_check_que_falhou_conta_como_registrado(self):
        falhou = {"codigo": 1, "stdout": json.dumps([{"name": "testes", "state": "FAILURE", "bucket": "fail"}])}
        self.assertEqual(self.rodar([falhou])[0], 0)


if __name__ == "__main__":
    unittest.main()
