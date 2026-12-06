"""Testes do scripts/metricas.py sobre um mini-vault sintetico (git em pasta temporaria).

Rodar: python -m unittest discover scripts/tests
Todos os dados sao inventados.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import metricas  # noqa: E402

TEXTO_SECRETO = "FRASE-SECRETA-QUE-NAO-PODE-SAIR"

NOTA_TPL = """---
id: {id}
status: {status}
tipo: {tipo}
tamanho: task
estagio: {estagio}
pr: []
atualizado: 2026-11-01
{extra}---

# {id} - nota de teste

## Objetivo
{secreto}

## Entendimento
Texto.

### Prova com dado real
nao se aplica - teste sintetico

## Definicao de pronto
- **Feliz:**
  - [{marca}] Quando A, entao B
- **Erro esperado:**
  - [ ] Quando C, entao D
- **Repeticao:** nao se aplica - sem repeticao
- **Limite:**
  - [ ] Quando E, entao F
- **Acesso indevido:** nao se aplica - sem acesso

## Contrato
- **C1.** {contrato}

## Registro de etapas
{registro}
"""

REGISTRO_COMPLETO = """- plan: concluido em 2026-11-02 · tipo feature · tamanho task · prova feita · skips: nenhum
- design: concluido em 2026-11-02 · prototipos 0 · etapas 3 · skips: prototipo (sem pergunta aberta)
- build: concluido em 2026-11-02 · modelo Opus · rodadas 2 · desvios 3 · falhas esperadas 0 · skips: nenhum
- verify: concluido em 2026-11-02 · modo leve · rodadas 1 · bloqueantes 1 · atencao 2 · candidatos 5 · refutados 2 · skips: raio de impacto
- ship: concluido em 2026-11-02 · ci verde · licoes 1 · skips: nenhum"""


NOTA_ANTIGA = """---
id: OLD-003
status: concluida
tipo: feature
concluida_em: 2026-11-05
---

# OLD-003 - nota antiga

## Objetivo
""" + TEXTO_SECRETO + """

## Revisao
Resultado da revisao: corrigir agora 0 · opcionais 1 · descartados 0 · modo unica

## Decisoes tomadas
Resultado do exec: precisa de decisao 1 · so registro 2 · decisoes do coder 0
"""


def nota(id_, tipo="feature", status="ativa", estagio="plan", extra="", marca=" ",
         contrato="Regra fixa.", registro="", corpo_extra=""):
    return NOTA_TPL.format(
        id=id_, tipo=tipo, status=status, estagio=estagio, extra=extra, marca=marca,
        contrato=contrato, registro=registro, secreto=TEXTO_SECRETO + "\n" + corpo_extra,
    )


class MiniVault:
    """Repositorio git temporario com commits datados."""

    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="minivault-")
        self.tasks = os.path.join(self.dir, "Tarefas")
        os.makedirs(os.path.join(self.tasks, "Pendentes"))
        os.makedirs(os.path.join(self.tasks, "Concluidas"))
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "teste@example.com")
        self.git("config", "user.name", "Teste")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *args, data=None):
        env = dict(os.environ)
        if data:
            env["GIT_AUTHOR_DATE"] = data
            env["GIT_COMMITTER_DATE"] = data
        return subprocess.run(["git", "-C", self.dir] + list(args), check=True,
                              capture_output=True, env=env).stdout.decode("utf-8")

    def escrever(self, rel, texto):
        caminho = os.path.join(self.tasks, rel)
        with open(caminho, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)

    def commit(self, msg, data):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg, data=data)

    def mover(self, de, para):
        self.git("mv", os.path.join("Tarefas", de), os.path.join("Tarefas", para))

    def limpar(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def montar_vault():
    """Cenario:
    - NOV-001 (fluxo novo): plan 09:00, design 11:00, build 15:00 (Contrato muda), verify 16:00 (x2), ship 17:00,
      concluida 18:00 no dia 2026-11-02.
    - NOV-002 (fluxo novo): plan, design, build sem alterar Contrato (so marca checkbox), parada em bloqueada.
    - OLD-001 (fluxo antigo): nova 2026-10-01 10:00 -> revisada x2 -> concluida 2026-10-02 10:00 (24 h).
    - FIX-001..FIX-004 (tipo fix, concluidas em nov): origem NOV-001, `anterior ao fluxo`, vazia e `externa`.
    - OLD-003 (formato antigo do confianca.py: sem `estagio`): nova task 04/11 09:00 -> PR aberto 12:00 (3 h),
      corrigir agora 0, precisa de decisao 1 + so registro 2.
    - EPI-001 (epico concluido): fora da conta do confianca.py e do fluxo novo.
    - FAT-001 (fatia do EPI-001): Registro com plan e design, so o commit de design; Prova aponta para a mae.
    """
    v = MiniVault()
    # OLD-001 - fluxo antigo
    v.escrever("Pendentes/Task - Antiga.md", nota("OLD-001", registro=""))
    v.commit("OLD-001: nova task (teste)", "2026-10-01T10:00:00-03:00")
    v.escrever("Pendentes/Task - Antiga.md", nota("OLD-001", contrato="r1"))
    v.commit("OLD-001: revisada", "2026-10-01T15:00:00-03:00")
    v.escrever("Pendentes/Task - Antiga.md", nota("OLD-001", contrato="r2"))
    v.commit("OLD-001: revisada", "2026-10-01T18:00:00-03:00")
    v.escrever("Pendentes/Task - Antiga.md", nota("OLD-001", status="concluida", contrato="r2",
                                                  extra="concluida_em: 2026-10-02\n"))
    v.mover("Pendentes/Task - Antiga.md", "Concluidas/Task - Antiga.md")
    v.commit("OLD-001: concluida", "2026-10-02T10:00:00-03:00")

    # NOV-001 - fluxo novo, Contrato alterado no build
    p = "Pendentes/Task - Nova um.md"
    reg1 = REGISTRO_COMPLETO.split("\n")
    v.escrever(p, nota("NOV-001", registro=reg1[0]))
    v.commit("NOV-001: plan", "2026-11-02T09:00:00-03:00")
    v.escrever(p, nota("NOV-001", estagio="design", registro="\n".join(reg1[:2])))
    v.commit("NOV-001: design", "2026-11-02T11:00:00-03:00")
    v.escrever(p, nota("NOV-001", estagio="build", contrato="Regra MUDADA.", marca="x",
                       registro="\n".join(reg1[:3])))
    v.commit("NOV-001: build", "2026-11-02T15:00:00-03:00")
    v.escrever(p, nota("NOV-001", estagio="verify", contrato="Regra MUDADA.", marca="x",
                       registro="\n".join(reg1[:4])))
    v.commit("NOV-001: verify", "2026-11-02T15:30:00-03:00")
    v.commit("NOV-001: verify", "2026-11-02T16:00:00-03:00")
    v.escrever(p, nota("NOV-001", estagio="ship", status="em-revisao", contrato="Regra MUDADA.", marca="x",
                       registro=REGISTRO_COMPLETO))
    v.commit("NOV-001: ship", "2026-11-02T17:00:00-03:00")
    v.escrever(p, nota("NOV-001", estagio="ship", status="concluida", contrato="Regra MUDADA.", marca="x",
                       registro=REGISTRO_COMPLETO, extra="concluida_em: 2026-11-02\n"))
    v.mover(p, "Concluidas/Task - Nova um.md")
    v.commit("NOV-001: concluida", "2026-11-02T18:00:00-03:00")

    # NOV-002 - fluxo novo, so checkbox marcado depois do design; uma parada
    p = "Pendentes/Task - Nova dois.md"
    v.escrever(p, nota("NOV-002", registro=reg1[0]))
    v.commit("NOV-002: plan", "2026-11-03T09:00:00-03:00")
    v.escrever(p, nota("NOV-002", estagio="design", registro="\n".join(reg1[:2])))
    v.commit("NOV-002: design", "2026-11-03T10:00:00-03:00")
    v.escrever(p, nota("NOV-002", estagio="build", status="bloqueada", marca="x",
                       registro="\n".join(reg1[:2])))
    v.commit("NOV-002: build parado", "2026-11-03T11:00:00-03:00")
    v.escrever(p, nota("NOV-002", estagio="build", marca="x", registro="\n".join(reg1[:3])))
    v.commit("NOV-002: build", "2026-11-03T12:00:00-03:00")

    # FIX-001..FIX-004 - escapes pelo campo origem (o corpo cita outra task, mas a citacao nao conta)
    origens = {"FIX-001": "origem: NOV-001\n", "FIX-002": "origem: anterior ao fluxo\n",
               "FIX-003": "origem:\n", "FIX-004": "origem: externa\n"}
    for dia, (fid, origem) in enumerate(sorted(origens.items()), start=12):
        v.escrever("Concluidas/Task - Corrige %s.md" % fid, nota(
            fid, tipo="fix", status="concluida", corpo_extra="Veio de [[Task - Antiga]] e de OLD-001.",
            extra=origem + "concluida_em: 2026-11-%d\n" % dia))
        v.commit("%s: plan" % fid, "2026-11-%dT10:00:00-03:00" % dia)

    # OLD-003 - formato antigo do confianca.py (sem a chave estagio)
    v.escrever("Concluidas/Task - Antiga tres.md", NOTA_ANTIGA)
    v.commit("OLD-003: nova task (teste)", "2026-11-04T09:00:00-03:00")
    v.commit("OLD-003: implementada", "2026-11-04T10:00:00-03:00")
    v.commit("OLD-003: PR aberto", "2026-11-04T12:00:00-03:00")
    v.commit("OLD-003: publicada", "2026-11-04T15:00:00-03:00")

    # EPI-001 - epico concluido: conteiner, fora da conta
    v.escrever("Concluidas/Task - Epico.md", nota(
        "EPI-001", status="concluida", extra="concluida_em: 2026-11-20\n").replace("tamanho: task", "tamanho: epico"))
    v.commit("EPI-001: plan", "2026-11-20T10:00:00-03:00")

    # FAT-001 - fatia do epico: herda da nota-mae o commit de plan e a Prova
    v.escrever("Pendentes/Task - Fatia.md", nota(
        "FAT-001", estagio="design", extra='pai: "[[Task - Epico]]"\n', registro="\n".join(reg1[:2]),
    ).replace("nao se aplica - teste sintetico", "Ver a mae."))
    v.commit("FAT-001: design", "2026-11-21T10:00:00-03:00")

    # NOV-003 - fluxo novo sem commit de plan, build e verify (so design, ship e concluida),
    # com rajada de commits na sincronizacao
    p = "Pendentes/Task - Nova tres.md"
    v.escrever(p, nota("NOV-003", estagio="design", registro="\n".join(reg1[:2])))
    v.commit("NOV-003: design", "2026-11-10T09:00:00-03:00")
    v.escrever(p, nota("NOV-003", estagio="ship", registro=REGISTRO_COMPLETO))
    v.commit("NOV-003: ship", "2026-11-10T14:00:00-03:00")
    v.escrever(p, nota("NOV-003", estagio="ship", status="concluida", registro=REGISTRO_COMPLETO,
                       extra="concluida_em: 2026-11-10\n"))
    v.commit("NOV-003: concluida", "2026-11-10T14:01:00-03:00")

    # OLD-002 - fluxo antigo com o vocabulario de outubro
    p = "Pendentes/Task - Antiga dois.md"
    v.escrever(p, nota("OLD-002"))
    v.commit("OLD-002: nova task (teste)", "2026-10-10T09:00:00-03:00")
    v.commit("OLD-002: implementada", "2026-10-10T10:00:00-03:00")
    v.commit("OLD-002: divergencias aceitas", "2026-10-10T10:30:00-03:00")
    v.commit("OLD-002: revisao registrada (2 opcionais)", "2026-10-10T11:00:00-03:00")
    v.commit("OLD-002: review registrado (sem correcoes)", "2026-10-10T12:00:00-03:00")
    v.escrever(p, nota("OLD-002", status="concluida", extra="concluida_em: 2026-10-10\n"))
    v.commit("OLD-002: concluida", "2026-10-10T13:00:00-03:00")
    return v


class TestParseRegistro(unittest.TestCase):
    def test_linha_build_com_variacoes(self):
        r = metricas.parse_linha_registro(
            "- build: concluido em 2026-11-23 · modelo Opus · rodadas 2 · desvios 6 · falhas esperadas 0 · skips: nenhum")
        self.assertTrue(r["valida"])
        self.assertEqual(r["campos"]["modelo"], "opus")
        self.assertEqual(r["campos"]["desvios"], 6)
        self.assertEqual(r["campos"]["falhas esperadas"], 0)
        self.assertEqual(r["n_skips"], 0)

    def test_modelo_sessao_e_minusculo(self):
        for modelo in ("sessao", "opus", "OPUS"):
            r = metricas.parse_linha_registro(
                "- build: concluido em 2026-11-22 · modelo %s · rodadas 1 · desvios 1 · falhas esperadas 0 · skips: nenhum" % modelo)
            self.assertTrue(r["valida"], modelo)

    def test_campo_ausente_invalida_sem_quebrar(self):
        r = metricas.parse_linha_registro("- build: concluido em 2026-11-22 · modelo sessao · rodadas 1 · skips: nenhum")
        self.assertFalse(r["valida"])
        self.assertIn("falta desvios", r["problemas"])
        self.assertNotIn("desvios", r["campos"])

    def test_linha_formato_antigo_sem_data(self):
        r = metricas.parse_linha_registro("- verify: bloqueantes 2 · atencao 1")
        self.assertIsNotNone(r)
        self.assertFalse(r["valida"])
        self.assertEqual(r["campos"]["bloqueantes"], 2)

    def test_verify_com_e_sem_candidatos(self):
        sem = metricas.parse_linha_registro(
            "- verify: concluido em 2026-11-22 · modo leve · rodadas 0 · bloqueantes 0 · atencao 1 · refutados 0 · skips: revisores, raio de impacto")
        self.assertTrue(sem["valida"])
        self.assertEqual(sem["n_skips"], 2)
        self.assertEqual(sem["skips_sem_motivo"], 2)
        com = metricas.parse_linha_registro(
            "- verify: concluido em 2026-11-22 · modo leve · rodadas 0 · bloqueantes 0 · atencao 1 · candidatos 4 · refutados 3 · skips: app real (so API, sem tela)")
        self.assertEqual(com["campos"]["candidatos"], 4)
        self.assertEqual(com["skips_sem_motivo"], 0)
        self.assertEqual(com["n_skips"], 1)

    def test_linha_close(self):
        r = metricas.parse_linha_registro(
            "- close: concluido em 2026-11-24 · merge em 2026-11-23 · debitos criados 1 · debitos removidos 2 · skips: nenhum")
        self.assertTrue(r["valida"])
        self.assertEqual(r["campos"]["debitos removidos"], 2)

    def test_registro_da_nota(self):
        reg = metricas.parse_registro(nota("X-001", registro=REGISTRO_COMPLETO))
        self.assertEqual(sorted(reg), ["build", "design", "plan", "ship", "verify"])
        self.assertTrue(all(r["valida"] for r in reg.values()))

    def test_motivo_entre_parenteses_vale_para_o_grupo(self):
        r = metricas.parse_linha_registro(
            "- ship: concluido em 2026-11-22 · ci verde · licoes 0 · skips: integrar base, push (repositorio sem PR), changelog")
        self.assertEqual(r["n_skips"], 3)
        # "integrar base" usa o motivo de "push"; "changelog" vem depois do ultimo motivo
        self.assertEqual(r["skips_sem_motivo"], 1)

    def test_linha_que_nao_e_registro(self):
        self.assertIsNone(metricas.parse_linha_registro("- texto livre qualquer"))


class TestContrato(unittest.TestCase):
    def test_c1_vale_sempre(self):
        self.assertTrue(metricas.checar_contrato(nota("X-001", contrato="Regra.")))

    def test_fatia_que_cita_cn_da_mae(self):
        t = nota("X-002", extra='pai: "[[Task - Mae]]"\n').replace("- **C1.** Regra fixa.", "- Ver C6 da nota-mae.")
        self.assertNotIn("C1", metricas.secao(t, "Contrato"))
        self.assertTrue(metricas.checar_contrato(t))

    def test_fatia_com_link_para_a_mae(self):
        t = nota("X-003", extra='pai: "[[Task - Mae]]"\n').replace(
            "- **C1.** Regra fixa.", "- Vale o Contrato de [[Task - Mae|nota-mae]].")
        self.assertTrue(metricas.checar_contrato(t))

    def test_sem_pai_cn_nao_basta(self):
        t = nota("X-004").replace("- **C1.** Regra fixa.", "- Ver C6 da nota-mae.")
        self.assertFalse(metricas.checar_contrato(t))

    def test_fatia_sem_cn_e_sem_link(self):
        t = nota("X-005", extra='pai: "[[Task - Mae]]"\n').replace("- **C1.** Regra fixa.", "- Ver a nota-mae.")
        self.assertFalse(metricas.checar_contrato(t))


class TestSkipComMotivoNoCorpo(unittest.TestCase):
    REGISTRO = ("- design: concluido em 2026-11-02 · prototipos 0 · etapas 3 · skips: prototipo, nomes\n"
                "- build: concluido em 2026-11-02 · modelo opus · rodadas 1 · desvios 0 · falhas esperadas 0"
                " · skips: commit por etapa")

    def sem_motivo(self, corpo):
        t = nota("X-010", registro=self.REGISTRO).replace("## Registro de etapas", corpo + "\n## Registro de etapas")
        return metricas.skips_sem_motivo_na_nota(t, metricas.parse_registro(t))

    def test_sem_marca_no_corpo_todo_skip_fica_sem_motivo(self):
        self.assertEqual(self.sem_motivo(""), 3)

    def test_motivo_na_secao_do_estagio(self):
        design = "## Design\n### Perguntas resolvidas\nskip: sem pergunta aberta.\n### Nomes\n- Nomes: skip - sem nome novo\n"
        self.assertEqual(self.sem_motivo(design), 1)  # falta so o do build
        self.assertEqual(self.sem_motivo(design + "## Execucao\n- Commit por etapa: skip (uma etapa so)\n"), 0)

    def test_motivo_de_outro_estagio_nao_conta(self):
        # tres marcas na secao do build nao cobrem os dois skips do design
        execucao = "## Execucao\nskip: a\nskip: b\nskip: c\n"
        self.assertEqual(self.sem_motivo(execucao), 2)

    def test_marca_sem_motivo_nao_conta(self):
        self.assertEqual(self.sem_motivo("## Design\n- Prototipo: skip\n- usa PUPPETEER_SKIP_DOWNLOAD: true\n"), 3)


class TestHerancaDaFatia(unittest.TestCase):
    PAI = 'pai: "[[Task - Mae]]"\n'

    def prova(self, texto, extra=""):
        return metricas.checar_prova(nota("X-020", extra=extra).replace("nao se aplica - teste sintetico", texto))

    def test_prova_propria(self):
        self.assertEqual(self.prova("nao se aplica - teste sintetico"), "propria")

    def test_fatia_que_aponta_para_a_mae_herda_a_prova(self):
        self.assertEqual(self.prova("Ver a mae.", self.PAI), "herdada")
        self.assertEqual(self.prova("Esta em [[Task - Mae|a nota do epico]].", self.PAI), "herdada")

    def test_sem_pai_ou_sem_apontar_nao_herda(self):
        self.assertEqual(self.prova("Ver a mae."), "")
        self.assertEqual(self.prova("Texto qualquer.", self.PAI), "")
        self.assertEqual(self.prova("<preencher>", self.PAI), "")


class TestRegraN(unittest.TestCase):
    def test_abaixo_de_10_sem_percentual(self):
        ind = metricas.percentual(["A-1"], ["A-%d" % i for i in range(1, 10)])
        self.assertIsNone(ind["valor"])
        self.assertEqual(ind["contagem"], 1)
        self.assertEqual(ind["n"], 9)
        self.assertEqual(ind["ids_sim"], ["A-1"])
        self.assertEqual(metricas.fmt(ind), "1 de 9")

    def test_a_partir_de_10_com_percentual(self):
        ind = metricas.percentual(["A-1", "A-2"], ["A-%d" % i for i in range(1, 11)])
        self.assertEqual(ind["valor"], 20.0)


class TestRevisaoConfianca(unittest.TestCase):
    VERIFY = ("- verify: concluido em 2026-11-02 · modo leve · rodadas 1 · bloqueantes {n}"
              " · atencao 2{candidatos} · refutados 2 · skips: nenhum")

    def linha(self, n=0, candidatos=True):
        return self.VERIFY.format(n=n, candidatos=" · candidatos 5" if candidatos else "")

    def ler(self, registros):
        with tempfile.TemporaryDirectory() as pasta:
            for i, registro in enumerate(registros):
                with open(os.path.join(pasta, "%d.md" % i), "w", encoding="utf-8") as f:
                    f.write(nota("TST-%03d" % i, status="concluida", estagio="ship",
                                 extra="concluida_em: 2026-11-02\n", registro=registro))
            tarefas, ignoradas, fora = metricas.conf_ler_tarefas(
                pasta, {"novo": ({}, {}), "antigo": ({}, {})})
        self.assertEqual((ignoradas, fora), (0, 0))
        return tarefas

    def test_com_e_sem_candidatos_le_zero_e_bloqueantes(self):
        for candidatos in (False, True):
            for n in (0, 2):
                with self.subTest(candidatos=candidatos, bloqueantes=n):
                    tarefas = self.ler([self.linha(n, candidatos)])
                    self.assertEqual(tarefas[0]["corrigir_agora"], n)
                    resultado = metricas.conf_metricas(tarefas)
                    self.assertEqual(resultado["revisao_sem_bloqueante"]["n"], 1)
                    self.assertEqual(resultado["revisao_sem_bloqueante"]["contagem"], int(n == 0))
                    self.assertEqual(resultado["sem_dado"]["revisao"], 0)

    def test_primeira_revisao_valida_prevalece_sobre_a_ultima(self):
        for candidatos in (False, True):
            with self.subTest(candidatos=candidatos):
                registro = self.linha(2, candidatos) + "\n" + self.linha(0)
                self.assertEqual(self.ler([registro])[0]["corrigir_agora"], 2)

    def test_invalida_antes_da_valida_e_ausencia_de_dado(self):
        valida = self.linha(2)
        invalidas = ("", valida.replace("bloqueantes 2", "bloqueantes abc"),
                     valida.replace("bloqueantes 2 · ", ""),
                     valida.replace("candidatos 5", "candidatos abc"),
                     valida.replace("modo leve", "modo desconhecido"),
                     valida.replace("atencao 2 · candidatos 5", "candidatos 5 · atencao 2"),
                     valida.replace(" · skips: nenhum", ""), valida.replace("skips: nenhum", "skips:"))
        for invalida in invalidas:
            with self.subTest(invalida=invalida):
                tarefas = self.ler([invalida])
                self.assertIsNone(tarefas[0]["corrigir_agora"])
                resultado = metricas.conf_metricas(tarefas)
                self.assertEqual(resultado["revisao_sem_bloqueante"]["n"], 0)
                self.assertEqual(resultado["sem_dado"]["revisao"], 1)
                self.assertEqual(self.ler([invalida + "\n" + valida])[0]["corrigir_agora"], 2)

    def test_skips_com_separador_no_texto_continua_valido(self):
        for candidatos in (False, True):
            with self.subTest(candidatos=candidatos):
                linha = self.linha(0, candidatos).replace("skips: nenhum", "skips: revisores (sem tempo · prazo)")
                self.assertEqual(self.ler([linha])[0]["corrigir_agora"], 0)

    def test_percentual_inclui_registros_dos_dois_formatos(self):
        registros = [self.linha(0 if i < 9 else 2, candidatos=i % 2 == 0) for i in range(12)]
        resultado = metricas.conf_metricas(self.ler(registros))
        self.assertEqual(resultado["revisao_sem_bloqueante"]["n"], 12)
        self.assertEqual(resultado["revisao_sem_bloqueante"]["contagem"], 9)
        self.assertEqual(resultado["revisao_sem_bloqueante"]["valor"], 75.0)
        self.assertEqual(resultado["sem_dado"]["revisao"], 0)


class TestMiniVault(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = montar_vault()
        cls.vault = metricas.Vault(cls.v.dir, "Tarefas")
        cls.vault.carregar_historicos(cls.vault.notas)

    @classmethod
    def tearDownClass(cls):
        cls.v.limpar()

    def test_fluxo_novo_e_antigo(self):
        self.assertEqual(self.vault.por_id["NOV-001"].fluxo, "novo")
        self.assertEqual(self.vault.por_id["OLD-001"].fluxo, "antigo")

    def test_vault_por_outro_caminho_para_a_mesma_pasta_tem_historico(self):
        # O git devolve a raiz com o caminho real; o config pode usar um link simbolico (o /tmp do macOS)
        # ou o nome curto do Windows (C:\Users\RUNNER~1). As duas formas tem de achar o mesmo historico.
        link = os.path.join(tempfile.mkdtemp(), "vault-por-link")
        try:
            os.symlink(self.v.dir, link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("sistema sem permissao para link simbolico")
        try:
            vault = metricas.Vault(link, "Tarefas")
            vault.carregar_historicos(vault.notas)
            self.assertEqual(len(vault.por_id["NOV-001"].historico), 6)
        finally:
            os.remove(link) if os.path.islink(link) else None
            shutil.rmtree(os.path.dirname(link), ignore_errors=True)

    def test_historico_segue_movimento_de_pasta(self):
        n = self.vault.por_id["NOV-001"]
        self.assertEqual(len(n.historico), 6)  # o 2o verify e commit vazio
        self.assertTrue(all(v is not None for v in n.versoes))

    def test_contrato_alterado_depois_do_design(self):
        self.assertEqual(metricas.contrato_alterado(self.vault.por_id["NOV-001"]), "build")

    def test_checkbox_marcado_nao_conta_como_alteracao(self):
        self.assertEqual(metricas.contrato_alterado(self.vault.por_id["NOV-002"]), "")

    def test_sem_design_nao_se_aplica(self):
        self.assertIsNone(metricas.contrato_alterado(self.vault.por_id["OLD-001"]))

    def test_tempo_por_estagio(self):
        t = metricas.tempos_estagio(self.vault.por_id["NOV-001"])
        # plan nao tem estagio anterior: fica fora
        self.assertEqual(t, {"design": 2.0, "build": 4.0, "verify": 1.0, "ship": 1.0, "concluida": 1.0})

    def test_tempo_por_estagio_so_entre_commits_consecutivos(self):
        n = self.vault.por_id["NOV-003"]
        # sem build e verify: ship nao e calculado (o anterior, verify, nao tem commit)
        self.assertEqual(metricas.tempos_estagio(n), {"concluida": 0.0})

    def test_cobertura_dos_commits_de_estagio(self):
        self.assertTrue(metricas.cobertura_commits(self.vault.por_id["NOV-001"]))
        self.assertFalse(metricas.cobertura_commits(self.vault.por_id["NOV-003"]))
        self.assertIsNone(metricas.cobertura_commits(self.vault.por_id["OLD-001"]))

    def test_fatia_herda_o_commit_de_plan_da_mae(self):
        fatia = self.vault.por_id["FAT-001"]
        self.assertEqual(fatia.rotulos("plan"), [])
        self.assertEqual(metricas.estagios_sem_commit(fatia), [])
        self.assertTrue(metricas.cobertura_commits(fatia))
        self.assertEqual([m.id for m in metricas.maes(self.vault, fatia)], ["EPI-001"])
        # nota sem pai continua precisando do commit de plan; a heranca cobre so o plan
        self.assertEqual(metricas.estagios_sem_commit(self.vault.por_id["NOV-003"]), ["build", "plan", "verify"])

    def test_vocabulario_de_revisao_no_fluxo_antigo(self):
        n = self.vault.por_id["OLD-002"]
        self.assertEqual(n.fluxo, "antigo")
        # revisao registrada + review registrado = 2 rodadas; divergencias nao conta
        self.assertEqual(len(n.rotulos("revisada")), 2)
        self.assertEqual(metricas.estagios_repetidos(n), 1)
        self.assertIsNone(metricas.rotulo_canonico("divergencias"))

    def test_retrabalho(self):
        self.assertEqual(metricas.estagios_repetidos(self.vault.por_id["NOV-001"]), 1)
        self.assertEqual(metricas.estagios_repetidos(self.vault.por_id["OLD-001"]), 1)

    def test_parada_bloqueada(self):
        p = metricas.paradas(self.vault.por_id["NOV-002"])
        self.assertEqual(len(p), 1)
        self.assertEqual(p[0][1], "build")

    def confianca_nov(self):
        commits = metricas.conf_commits(self.vault.git, "main")
        tarefas, ignoradas, fora = metricas.conf_ler_tarefas(os.path.join(self.v.tasks, "Concluidas"), commits)
        self.assertEqual((ignoradas, fora), (0, 1))  # EPI-001 fora da conta
        return metricas.conf_metricas([t for t in tarefas if t["concluida"].strftime("%Y-%m") == "2026-11"])

    def test_escape_pelo_campo_origem(self):
        esc = self.confianca_nov()["escapes"]
        # so FIX-001 (origem = ID); a citacao de OLD-001 no corpo nao conta
        self.assertEqual(esc["pares"], [["FIX-001", "NOV-001"]])
        self.assertEqual(esc["valor"], 1)
        self.assertEqual(esc["sem_dado"]["sem_origem"], ["FIX-003"])
        self.assertEqual(esc["sem_dado"]["anterior_ao_fluxo"], ["FIX-002"])
        self.assertEqual(esc["sem_dado"]["externa"], ["FIX-004"])
        self.assertEqual(esc["fixes_no_recorte"], 4)

    def test_horas_do_inicio_ao_pr(self):
        h = self.confianca_nov()["horas_do_inicio_ao_pr"]
        # NOV-001: 1o plan 09:00 -> 1o ship 17:00 = 8 h; OLD-003: nova task 09:00 -> 1o PR aberto 12:00 = 3 h
        self.assertEqual(h["detalhe"], {"NOV-001": 8.0, "OLD-003": 3.0})
        self.assertEqual(h["valor"]["mediana"], 5.5)

    def test_revisao_sem_bloqueante_e_divergencias(self):
        c = self.confianca_nov()
        # NOV-001 tem um bloqueante e candidatos; OLD-003 tem zero no formato anterior ao fluxo.
        self.assertEqual(c["revisao_sem_bloqueante"]["ids"], ["NOV-001", "OLD-003"])
        self.assertEqual(c["revisao_sem_bloqueante"]["ids_sim"], ["OLD-003"])
        self.assertEqual(c["revisao_sem_bloqueante"]["contagem"], 1)
        self.assertEqual(c["divergencias_por_task"]["detalhe"], {"NOV-001": 3, "OLD-003": 3})
        self.assertEqual(c["divergencias_por_task"]["valor"], 3.0)
        self.assertEqual(c["concluidas"]["n"], 6)
        self.assertEqual(c["sem_dado"], {"revisao": 4, "exec": 4, "horas_ate_o_pr": 4, "escapes": 1})

    def test_execucao_completa_so_le_o_vault_e_nao_vaza_texto(self):
        antes = self.v.git("status", "--porcelain") + self.v.git("rev-parse", "HEAD")
        saida = tempfile.mkdtemp(prefix="metricas-saida-")
        try:
            cfg = os.path.join(saida, "config.json")
            with open(cfg, "w", encoding="utf-8") as f:
                json.dump({"vault": self.v.dir, "pasta_tasks": "Tarefas", "repositorios": []}, f)
            rc = metricas.main(["--config", cfg, "--mes", "2026-11", "--meses-anteriores", "1",
                                "--saida", saida, "--sem-gh"])
            self.assertEqual(rc, 0)
            with open(os.path.join(saida, "metricas-2026-11.json"), encoding="utf-8") as f:
                txt_json = f.read()
            with open(os.path.join(saida, "metricas-2026-11.md"), encoding="utf-8") as f:
                txt_md = f.read()
            for txt in (txt_json, txt_md):
                self.assertNotIn(TEXTO_SECRETO, txt)
                self.assertNotIn("Task - ", txt)
            dados = json.loads(txt_json)
            nov = dados["periodos"][0]
            self.assertEqual(nov["mes"], "2026-11")
            self.assertEqual(dados["periodos"][1]["mes"], "2026-10")
            ga = nov["fluxo_novo"]["grupos"]["A"]
            self.assertEqual(ga["contrato_ou_dod_alterado_apos_design"]["ids_sim"], ["NOV-001"])
            self.assertIsNone(ga["contrato_ou_dod_alterado_apos_design"]["valor"])  # N < 10
            self.assertNotIn("Experimental", txt_md)
            self.assertNotIn("experimental", nov["fluxo_novo"])
            # escapes e horas no resumo, marcados com a mesma definicao do confianca.py
            resumo = txt_md.split("## Resumo")[1].split("##")[0]
            self.assertIn("Escapes (mesma definicao do confianca.py): 1", resumo)
            self.assertIn("Horas do inicio ao PR (mesma definicao do confianca.py)", resumo)
            self.assertEqual(nov["fluxo_novo"]["grupos"]["C"]["problemas_depois_do_verify"]["detalhe"],
                             {"NOV-001": ["escape"]})
            gb = nov["fluxo_novo"]["grupos"]["B"]
            self.assertEqual(gb["cobertura_commits_estagio"]["ids_sim"], ["FAT-001", "NOV-001", "NOV-002"])
            self.assertEqual(gb["cobertura_commits_estagio"]["plan_herdado"], ["FAT-001"])
            self.assertEqual(gb["cobertura_commits_estagio"]["maes_sem_commit_plan"], [])
            # recorte do confianca.py no fluxo novo: o epico fica fora da conta
            self.assertNotIn("EPI-001", nov["fluxo_novo"]["tasks"]["ids"])
            self.assertEqual(nov["fluxo_novo"]["fora_da_conta"]["ids"], ["EPI-001"])
            gd = nov["fluxo_novo"]["grupos"]["D"]
            self.assertEqual(gd["prova_com_dado_real"]["herdada"], ["FAT-001"])
            self.assertIn("FAT-001", gd["prova_com_dado_real"]["ids_sim"])
            # skips do Registro de teste sem marca no corpo: continuam sem motivo
            self.assertEqual(gd["skips_com_motivo"]["skips_sem_motivo"], {"NOV-001": 1, "NOV-003": 1})
            self.assertNotIn("plan", gb["tempo_por_estagio_horas"])
            ret = dados["periodos"][1]["fluxo_antigo"]["grupos"]["B"]["retrabalho_revisao_repetida"]
            self.assertEqual(ret["detalhe"], {"OLD-001": 1, "OLD-002": 1})
            self.assertEqual(dados["periodos"][1]["fluxo_antigo"]["tasks"]["ids"], ["OLD-001", "OLD-002"])
            self.assertIn("NOV-001", txt_md)
            self.assertIn("| Indicador | 2026-11 | 2026-10 |", txt_md)
            self.assertEqual(sorted(os.listdir(saida)),
                             ["config.json", "metricas-2026-11.json", "metricas-2026-11.md"])
        finally:
            shutil.rmtree(saida, ignore_errors=True)
        depois = self.v.git("status", "--porcelain") + self.v.git("rev-parse", "HEAD")
        self.assertEqual(antes, depois)


if __name__ == "__main__":
    unittest.main()
