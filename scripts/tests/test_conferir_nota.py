"""Testes do task-comum/conferir_nota.py sobre notas sinteticas.

Rodar: python -m unittest discover scripts/tests
Todos os dados sao inventados.
"""

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "task-comum")))

import conferir_nota  # noqa: E402

SEGREDO = "FRASE-SECRETA-QUE-NAO-PODE-SAIR"

FRONTMATTER = """---
id: TST-001
status: {status}
tipo: {tipo}
tamanho: task
estagio: {estagio}
pr: {pr}
atualizado: 2026-12-06
---

# TST-001 - nota de teste

## Objetivo
""" + SEGREDO + "\n"

PLAN = """
## Entendimento
Texto.

### Prova com dado real
nao se aplica - teste sintetico

## Definicao de pronto
- **Feliz:**
  - [ ] Quando A, entao B
- **Erro esperado:**
  - [ ] Quando C, entao D
- **Repeticao:** nao se aplica - sem repeticao
- **Limite:** nao se aplica - sem limite
- **Acesso indevido:** nao se aplica - sem acesso

## Contrato
- **C1.** Resposta igual a hoje.
"""

DESIGN = """
## Design

### Plano de testes
| Categoria | Frase | Nivel |
|---|---|---|
| feliz | quando A, entao B | integracao |
| erro esperado | quando C, entao D | integracao |

### Etapas
{etapas}
"""

EXECUCAO = "\n## Execucao\nBranch e commits.\n"

VERIFICACAO = """
## Verificacao

**Atencao (vai para o PR):**
{atencao}

**Nota (nao vai para o PR):**
- item de nota
"""

ENTREGA = "\n## Entrega\nPR #12 aberto para main.\n"

RESULTADO = "\n## Resultado\nPR #12 mergeado em main em 06/12/2026.\n"

LINHAS_REGISTRO = {
    "plan": "- plan: concluido em 2026-12-01 · tipo feature · tamanho task · prova nao se aplica · skips: nenhum",
    "design": "- design: concluido em 2026-12-02 · prototipos 0 · etapas 2 · skips: prototipo (sem pergunta aberta)",
    "build": "- build: concluido em 2026-12-03 · modelo sonnet · rodadas 1 · desvios 0 · falhas esperadas 0 · skips: nenhum",
    "verify": "- verify: concluido em 2026-12-04 · modo leve · rodadas 0 · bloqueantes 0 · atencao 1 · candidatos 2 · refutados 1 · skips: nenhum",
    "ship": "- ship: concluido em 2026-12-05 · ci verde · licoes 0 · skips: nenhum",
    "close": "- close: concluido em 2026-12-06 · merge em 2026-12-06 · debitos criados 0 · debitos removidos 0 · skips: nenhum",
}

ORDEM = ["plan", "design", "build", "verify", "ship", "close"]


def nota(ate="ship", tipo="feature", etapas=2, atencao=1, pr="[https://exemplo/pr/12]", registro=None, sem=()):
    """Nota completa ate o estagio `ate`. `sem` tira secoes pelo nome do estagio."""
    status = "concluida" if ate == "close" else ("em-revisao" if ate == "ship" else "ativa")
    estagio = "ship" if ate == "close" else ate
    partes = [FRONTMATTER.format(status=status, tipo=tipo, estagio=estagio, pr=pr)]
    if ate == "close":
        partes[0] = partes[0].replace("atualizado:", "concluida_em: 2026-12-06\natualizado:")
    blocos = {
        "plan": PLAN,
        "design": DESIGN.format(etapas="\n".join("%d. etapa %d - modulo - fica verde: `t%d`" % (i, i, i)
                                                 for i in range(1, etapas + 1))),
        "build": EXECUCAO,
        "verify": VERIFICACAO.format(atencao="\n".join("- item %d" % i for i in range(1, atencao + 1)) or "Nada."),
        "ship": ENTREGA,
        "close": RESULTADO,
    }
    feitos = ORDEM[: ORDEM.index(ate) + 1]
    partes += [blocos[e] for e in feitos if e not in sem]
    linhas = registro if registro is not None else [LINHAS_REGISTRO[e] for e in feitos]
    partes.append("\n## Registro de etapas\n" + "\n".join(linhas) + "\n")
    return "".join(partes)


class ConferirNotaTest(unittest.TestCase):
    def test_nota_completa_em_cada_estagio_nao_tem_problema(self):
        for estagio in ORDEM:
            with self.subTest(estagio=estagio):
                self.assertEqual(conferir_nota.conferir(nota(ate=estagio)), [])

    def test_sem_estagio_usa_o_da_nota_e_close_quando_concluida(self):
        texto = nota(ate="close", sem=("close",))
        self.assertIn("close: falta a secao Resultado", conferir_nota.conferir(texto))

    def test_estagio_explicito_confere_so_ate_ele(self):
        texto = nota(ate="build", sem=("build",))
        self.assertEqual(conferir_nota.conferir(texto, "design"), [])
        self.assertIn("build: falta a secao Execucao", conferir_nota.conferir(texto, "build"))

    def test_frontmatter_fora_da_lista(self):
        texto = nota(ate="plan").replace("tipo: feature", "tipo: melhoria")
        self.assertIn("frontmatter: tipo fora da lista", conferir_nota.conferir(texto))

    def test_categoria_da_definicao_de_pronto_sem_frase_nem_motivo(self):
        texto = nota(ate="plan").replace("- **Limite:** nao se aplica - sem limite", "- **Limite:**")
        self.assertIn("plan: Definicao de pronto sem as 5 categorias (frase ou 'nao se aplica - motivo')",
                      conferir_nota.conferir(texto))

    def test_contrato_sem_c1(self):
        texto = nota(ate="plan").replace("- **C1.** Resposta igual a hoje.", "- ...")
        self.assertIn("plan: Contrato sem C1", conferir_nota.conferir(texto))

    def test_contrato_com_item_nao_preenchido(self):
        for corpo in ("", "...", "…", "<regra>"):
            for numero in (1, 2):
                with self.subTest(corpo=corpo, numero=numero):
                    item = "- **C%d.** %s" % (numero, corpo)
                    texto = nota(ate="plan").replace(
                        "- **C1.** Resposta igual a hoje.",
                        item if numero == 1 else "- **C1.** Resposta igual a hoje.\n" + item)
                    self.assertIn("plan: Contrato com 1 item(ns) nao preenchido(s)",
                                  conferir_nota.conferir(texto, so="plan"))

    def test_task_curta_e_contrato_em_multiplas_linhas(self):
        texto = nota(ate="design", etapas=1).replace(
            "- **C1.** Resposta igual a hoje.", "- **C1.**\n  Resposta igual a hoje...")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_contrato_incompleto_com_separador_depois_do_negrito(self):
        for marcador in ("C1:", "**C1**:", "**C1**.", "**C1:**"):
            with self.subTest(marcador=marcador):
                texto = nota(ate="plan").replace("**C1.** Resposta igual a hoje.", marcador + " ...")
                self.assertIn("plan: Contrato com 1 item(ns) nao preenchido(s)",
                              conferir_nota.conferir(texto, so="plan"))

    def test_contrato_herdado_continua_valido(self):
        for contrato in ("- Ver C6 da nota-mae.", "- Vale o Contrato de [[Task - Mae]]."):
            with self.subTest(contrato=contrato):
                texto = nota(ate="plan").replace("atualizado:", 'pai: "[[Task - Mae]]"\natualizado:')
                texto = texto.replace("- **C1.** Resposta igual a hoje.", contrato)
                self.assertEqual(conferir_nota.conferir(texto, so="plan"), [])

    def test_so_design_nao_cobra_contrato_incompleto_do_plan(self):
        texto = nota(ate="design").replace("- **C1.** Resposta igual a hoje.", "- **C1.** ...")
        self.assertEqual(conferir_nota.conferir(texto, so="design"), [])

    def test_investigacao_nao_exige_definicao_de_pronto_nem_contrato(self):
        texto = nota(ate="plan", tipo="investigacao").replace("## Contrato", "## Outra")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_investigacao_concluida_no_plan_confere_so_o_plan(self):
        texto = nota(ate="plan", tipo="investigacao").replace("status: ativa", "status: concluida")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_decisao_e_mapa_concluidos_no_plan_conferem_so_o_plan(self):
        for troca in (("tipo: feature", "tipo: decisao"), ("tamanho: task", "tamanho: mapa")):
            with self.subTest(troca=troca[1]):
                texto = nota(ate="plan").replace("status: ativa", "status: concluida").replace(*troca)
                self.assertEqual(conferir_nota.conferir(texto), [])

    def test_mae_de_epico_fecha_sem_build_verify_e_ship(self):
        texto = nota(ate="close", sem=("design", "build", "verify", "ship"),
                     registro=[LINHAS_REGISTRO["plan"], LINHAS_REGISTRO["close"]]).replace("tamanho: task",
                                                                                         "tamanho: epico")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_categoria_nao_se_aplica_com_caixa_nao_conta_como_frase(self):
        texto = nota(ate="design").replace("- **Limite:** nao se aplica - sem limite",
                                           "- **Limite:**\n  - [ ] nao se aplica - sem limite")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_frase_com_reticencias_no_texto_nao_e_frase_do_modelo(self):
        texto = (nota(ate="design").replace("Quando A, entao B", "Quando A, entao o titulo e `chore: ...`")
                 .replace("| quando A, entao B |", "| quando A, entao o titulo e `chore: ...` |"))
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_frase_do_modelo_nao_preenchida_nao_conta(self):
        texto = nota(ate="plan").replace("- [ ] Quando C, entao D", "- [ ] Quando ..., entao ...")
        self.assertIn("plan: Definicao de pronto sem as 5 categorias (frase ou 'nao se aplica - motivo')",
                      conferir_nota.conferir(texto))

    def test_subitem_de_atencao_nao_conta_como_item(self):
        texto = nota(ate="verify", atencao=5).replace("- item 1", "- item 1\n  - detalhe a\n  - detalhe b")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_fatia_de_epico_pode_apontar_os_skips_do_plan_para_a_mae(self):
        plan = LINHAS_REGISTRO["plan"].replace("skips: nenhum", "skips: ver nota-mae")
        texto = nota(ate="design", registro=[plan, LINHAS_REGISTRO["design"]])
        fatia = texto.replace("atualizado:", 'pai: "[[Task - Mae]]"\natualizado:')
        self.assertEqual(conferir_nota.conferir(fatia), [])
        self.assertIn("registro: 1 skip(s) sem motivo", conferir_nota.conferir(texto))

    def test_ver_nota_mae_so_vale_na_linha_do_plan(self):
        design = LINHAS_REGISTRO["design"].replace("skips: prototipo (sem pergunta aberta)", "skips: ver nota-mae")
        texto = nota(ate="design", registro=[LINHAS_REGISTRO["plan"], design])
        fatia = texto.replace("atualizado:", 'pai: "[[Task - Mae]]"\natualizado:')
        self.assertIn("registro: 1 skip(s) sem motivo", conferir_nota.conferir(fatia))

    def test_so_o_estagio_ignora_problema_de_estagio_anterior(self):
        texto = (nota(ate="build")
                 .replace("- **Limite:** nao se aplica - sem limite", "- **Limite:**")
                 .replace("- **C1.** Resposta igual a hoje.", "- ...")
                 .replace("tipo: feature", "tipo: melhoria")
                 .replace("prova nao se aplica · skips: nenhum", "prova nao se aplica · skips: desenho"))
        self.assertEqual(conferir_nota.conferir(texto, so="build"), [])
        self.assertTrue(conferir_nota.conferir(texto))

    def test_so_o_estagio_aponta_o_que_o_proprio_estagio_escreveu(self):
        texto = nota(ate="build", sem=("build",)).replace("estagio: build", "estagio: construcao")
        self.assertEqual(conferir_nota.conferir(texto, so="build"),
                         ["frontmatter: estagio fora da lista", "build: falta a secao Execucao"])

    def test_so_o_estagio_confere_os_skips_da_propria_linha(self):
        build = LINHAS_REGISTRO["build"].replace("skips: nenhum", "skips: subagente")
        texto = nota(ate="build", registro=[LINHAS_REGISTRO[e] for e in ("plan", "design")] + [build])
        self.assertEqual(conferir_nota.conferir(texto, so="build"), ["registro: 1 skip(s) sem motivo"])

    def test_so_o_estagio_confere_so_os_campos_do_frontmatter_que_ele_escreve(self):
        texto = nota(ate="build").replace("status: ativa", "status: andando")
        self.assertEqual(conferir_nota.conferir(texto, so="build"), [])
        self.assertEqual(conferir_nota.conferir(texto, so="design"), [])
        self.assertIn("frontmatter: status fora da lista", conferir_nota.conferir(nota(ate="ship").replace(
            "status: em-revisao", "status: andando"), so="ship"))

    def test_close_confere_status_e_concluida_em_e_nao_o_estagio(self):
        fechada = nota(ate="close")
        self.assertEqual(conferir_nota.conferir(fechada.replace("estagio: ship", "estagio: x"), so="close"), [])
        sem_data = fechada.replace("concluida_em: 2026-12-06\n", "")
        esperado = "close: concluida_em ausente ou fora do formato AAAA-MM-DD"
        self.assertEqual(conferir_nota.conferir(sem_data, so="close"), [esperado])
        self.assertIn(esperado, conferir_nota.conferir(sem_data))
        self.assertIn(esperado, conferir_nota.conferir(fechada.replace("concluida_em: 2026-12-06",
                                                                       "concluida_em: 06/12/2026")))

    def test_so_design_aponta_frase_sem_linha_como_problema_do_design(self):
        texto = nota(ate="design").replace("| erro esperado | quando C, entao D | integracao |\n", "")
        problemas = conferir_nota.conferir(texto, so="design")
        self.assertTrue(problemas)
        self.assertTrue(all(p.startswith("design:") for p in problemas))

    def test_estagio_e_so_juntos_e_erro_de_uso(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as saida:
                conferir_nota.main(["nota.md", "--estagio", "plan", "--so", "plan"])
        self.assertEqual(saida.exception.code, 2)

    def test_so_plan_confere_o_frontmatter_inteiro(self):
        texto = nota(ate="plan").replace("tipo: feature", "tipo: melhoria")
        self.assertIn("frontmatter: tipo fora da lista", conferir_nota.conferir(texto, so="plan"))

    def test_linha_de_comando_com_so(self):
        texto = nota(ate="build").replace("- **C1.** Resposta igual a hoje.", "- ...")
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write(texto)
        try:
            with redirect_stdout(io.StringIO()) as saida:
                self.assertEqual(conferir_nota.main([f.name, "--so", "build"]), 0)
            self.assertEqual(saida.getvalue(), "conferir_nota: ok\n")
        finally:
            os.remove(f.name)

    def test_estagio_atual_sem_linha_no_registro(self):
        texto = nota(ate="verify", registro=[LINHAS_REGISTRO[e] for e in ("plan", "design", "build")])
        self.assertIn("verify: falta a linha no Registro de etapas", conferir_nota.conferir(texto))

    def test_mais_de_sete_etapas(self):
        self.assertIn("design: 8 etapas (maximo 7)", conferir_nota.conferir(nota(ate="design", etapas=8)))

    def test_etapa_alterada_conta_como_etapa(self):
        texto = nota(ate="design").replace("2. etapa 2", "- [alterada em 2026-12-03] 2. etapa 2")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_etapa_nao_preenchida_mesmo_ao_lado_de_uma_valida(self):
        for corpo in ("", "...", "…", "<o que muda> - <modulo> - fica verde: `<teste>`",
                      "Aplicar permissao - modulo - fica verde: `<teste>`"):
            for prefixo in ("", "- [alterada em 2026-12-03] "):
                with self.subTest(corpo=corpo, prefixo=prefixo):
                    texto = nota(ate="design").replace("2. etapa 2 - modulo - fica verde: `t2`",
                                                       prefixo + "2. " + corpo)
                    self.assertIn("design: 1 etapa(s) nao preenchida(s)",
                                  conferir_nota.conferir(texto, so="design"))

    def test_etapa_com_reticencias_em_texto_real_e_continuacao(self):
        texto = nota(ate="design", etapas=1).replace(
            "1. etapa 1 - modulo - fica verde: `t1`",
            "1.\n   Mostrar 'Carregando...' - modulo - fica verde: `t1`")
        self.assertEqual(conferir_nota.conferir(texto, so="design"), [])

    SEM_LINHA = "design: 1 frase(s) da Definicao de pronto sem linha com a mesma frase no Plano de testes"

    def test_frase_sem_linha_no_plano_de_testes(self):
        texto = nota(ate="design").replace("| erro esperado | quando C, entao D | integracao |\n", "")
        self.assertIn(self.SEM_LINHA, conferir_nota.conferir(texto))

    def test_linha_a_mais_nao_cobre_frase_que_falta(self):
        texto = nota(ate="design").replace("| erro esperado | quando C, entao D |",
                                           "| erro esperado | nao vira teste - depende de producao |")
        texto = texto.replace("| feliz | quando A, entao B | integracao |",
                              "| feliz | quando A, entao B | integracao |\n| contrato | log gravado (C1) | unidade |")
        self.assertIn(self.SEM_LINHA, conferir_nota.conferir(texto))

    def test_frase_resumida_na_tabela_e_apontada(self):
        texto = nota(ate="design").replace("| quando C, entao D |", "| erro: D |")
        self.assertIn(self.SEM_LINHA, conferir_nota.conferir(texto))

    def test_anotacao_referencia_ao_contrato_e_crase_nao_impedem_o_casamento(self):
        texto = (nota(ate="design")
                 .replace("- [ ] Quando C, entao D", "- [x] Quando `C`, entao D. *(alterado em 2026-12-02 no Design, aprovado por Fulano)*")
                 .replace("| quando C, entao D |", "| Quando C, entao D (ver C1) |"))
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_parenteses_desconhecidos_precisam_ir_para_a_tabela(self):
        for anotacao in ("(somente administrador)", "(nao regressao, ver C1)", "(roteiro assistido)",
                         "(ver C1, somente administrador)", "(alterado somente para administrador)"):
            with self.subTest(anotacao=anotacao):
                texto = nota(ate="design").replace("- [ ] Quando C, entao D", "- [ ] Quando C, entao D " + anotacao)
                self.assertIn(self.SEM_LINHA, conferir_nota.conferir(texto, so="design"))
                completo = texto.replace("| quando C, entao D |", "| quando C, entao D " + anotacao + " |")
                self.assertEqual(conferir_nota.conferir(completo, so="design"), [])

    def test_condicao_parentetica_alterada_na_tabela_e_apontada(self):
        texto = (nota(ate="design")
                 .replace("- [ ] Quando C, entao D", "- [ ] Quando C (somente administrador), entao D")
                 .replace("| quando C, entao D |", "| quando C (qualquer usuario), entao D |"))
        self.assertIn(self.SEM_LINHA, conferir_nota.conferir(texto, so="design"))

    def test_plano_de_testes_sem_a_coluna_frase(self):
        texto = nota(ate="design").replace("| Categoria | Frase | Nivel |", "| Categoria | Teste | Nivel |")
        self.assertIn("design: Plano de testes sem a coluna Frase", conferir_nota.conferir(texto))

    def test_mais_de_cinco_itens_de_atencao(self):
        self.assertIn("verify: 6 itens de Atencao (maximo 5 no PR; o excedente vai para a nota)",
                      conferir_nota.conferir(nota(ate="verify", atencao=6)))

    def test_atencao_vazia_com_nada(self):
        self.assertEqual(conferir_nota.conferir(nota(ate="verify", atencao=0)), [])

    def test_ship_sem_pr(self):
        self.assertIn("ship: sem PR no frontmatter e sem 'publicada no commit' na Entrega",
                      conferir_nota.conferir(nota(ate="ship", pr="[]")))

    def test_ship_de_repositorio_sem_pr(self):
        texto = nota(ate="ship", pr="[]").replace("PR #12 aberto para main.", "publicada no commit abc1234")
        self.assertEqual(conferir_nota.conferir(texto), [])

    def test_linha_do_registro_ausente_ou_fora_do_formato(self):
        linhas = [LINHAS_REGISTRO["plan"], "- design: concluido em 2026-12-02 · etapas 2 · skips: nenhum"]
        problemas = conferir_nota.conferir(nota(ate="build", registro=linhas))
        self.assertIn("design: linha do Registro fora do formato (falta prototipos)", problemas)
        self.assertIn("build: falta a linha no Registro de etapas", problemas)

    def test_skip_sem_motivo(self):
        linhas = [LINHAS_REGISTRO["plan"].replace("skips: nenhum", "skips: glossario")]
        self.assertIn("registro: 1 skip(s) sem motivo", conferir_nota.conferir(nota(ate="plan", registro=linhas)))


class LinhaDeComandoTest(unittest.TestCase):
    def rodar(self, texto, *args):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "nota.md")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(texto)
            saida = io.StringIO()
            with redirect_stdout(saida):
                codigo = conferir_nota.main([caminho, *args])
        return codigo, saida.getvalue()

    def test_nota_sem_problema_sai_com_zero(self):
        self.assertEqual(self.rodar(nota()), (0, "conferir_nota: ok\n"))

    def test_nota_com_problema_sai_com_um_e_sem_texto_da_nota(self):
        codigo, saida = self.rodar(nota(ate="ship", pr="[]").replace("tipo: feature", "tipo: x"))
        self.assertEqual(codigo, 1)
        self.assertTrue(saida.endswith("conferir_nota: 2 problemas\n"))
        self.assertNotIn(SEGREDO, saida)

    def test_nota_inexistente_sai_com_dois(self):
        with tempfile.TemporaryDirectory() as pasta, redirect_stderr(io.StringIO()):
            self.assertEqual(conferir_nota.main([os.path.join(pasta, "nao-existe.md")]), 2)


if __name__ == "__main__":
    unittest.main()
