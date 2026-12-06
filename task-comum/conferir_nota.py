#!/usr/bin/env python3
"""Confere se uma nota de task esta bem formada ate o estagio dela.

Uso:
    python task-comum/conferir_nota.py <nota.md> [--estagio <estagio> | --so <estagio>]

Sem --estagio, vale o estagio da nota: `close` quando `status: concluida` (exceto investigacao, decisao
e mapa, que terminam no Plan), senao o campo `estagio`.
Confere o estagio pedido e os anteriores que tem linha no Registro de etapas.
Com --so, confere so o que o estagio escreve (secao, linha do Registro, skips dela; no frontmatter,
so os campos que o estagio escreve; o Plan escreve o frontmatter inteiro). E o modo das skills.

Saida: uma linha por problema e a linha final `conferir_nota: ok` ou `conferir_nota: <N> problemas`.
Codigo de saida: 0 sem problema, 1 com problema, 2 erro de uso. Nenhum texto da nota vai para a
saida (LGPD): so o nome de cada conferencia.

Usa as regras de leitura de task-comum/nota.py, as mesmas do scripts/metricas.py. Somente biblioteca padrao.
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nota import (  # noqa: E402
    CATEGORIAS_DOD,
    ESTAGIOS_NOVOS,
    SECAO_DO_ESTAGIO,
    checar_contrato,
    checar_dod,
    checar_prova,
    frase_do_modelo,
    itens_nao_preenchidos,
    normalizar,
    parse_frontmatter,
    parse_registro,
    secao,
    skips_sem_motivo_na_nota,
)

ESTAGIOS = ESTAGIOS_NOVOS + ["close"]
STATUS = {"ativa", "aguardando", "bloqueada", "em-revisao", "pausada", "concluida"}
TIPOS = {"fix", "feature", "refatoracao", "investigacao", "docs", "infra", "decisao"}
TAMANHOS = {"task", "epico", "mapa"}
MAX_ETAPAS = 7
MAX_ATENCAO = 5

FRASE_RE = re.compile(r"^\s*[-*]\s*\[[ xX]\]\s*\S")
ETAPA_RE = re.compile(r"^[ \t]*(?:[-*][ \t]+\[alterada[^\]]*\][ \t]*)?\d+\.(?:[ \t]+(.*)|$)")
CONTRATO_RE = re.compile(r"^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?C\d+\b[.:]?(?:\*\*)?[.:]?[ \t]*(.*)$")
ANOTACAO_RE = re.compile(
    r"\((?:ver c\d+|alterado em \d{4}-\d{2}-\d{2} no design, aprovado por [^(),;\n<>]+)\)"
)


def conclui_no_plan(fm):
    """Investigacao, decisao e mapa terminam no Plan, sem Design nem Close."""
    return fm.get("tipo") in ("investigacao", "decisao") or fm.get("tamanho") == "mapa"


def estagio_da_nota(fm):
    if fm.get("status") == "concluida" and not conclui_no_plan(fm):
        return "close"
    return fm.get("estagio")


def tem_spec(fm):
    """Nota com Definicao de pronto e Contrato: nao e investigacao, decisao nem mapa."""
    return fm.get("tipo") not in ("investigacao", "decisao") and fm.get("tamanho") != "mapa"


def frases_dod(texto):
    corpo = secao(texto, "Definicao de pronto") or ""
    return [l for l in corpo.splitlines()
            if FRASE_RE.match(l) and not frase_do_modelo(l) and "nao se aplica" not in normalizar(l)]


def chave_da_frase(texto):
    """Ignora apenas `(ver Cn)` e a marca de alteracao aprovada documentada no Design.

    Outros parenteses preservam seu conteudo. Caixa de marcar, crase, pontuacao, acento
    e maiusculas nao distinguem frases (o titulo do teste e a propria frase).
    """
    s = normalizar(texto)
    s = re.sub(r"^\s*[-*]\s*\[[ x]\]\s*", "", s)
    s = ANOTACAO_RE.sub(" ", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def coluna_frase(corpo):
    """Chaves da coluna "Frase" do Plano de testes, ou None se a tabela nao tem essa coluna."""
    linhas = [l for l in (corpo or "").splitlines() if l.strip().startswith("|")]
    if not linhas:
        return set()
    cabecalho = [normalizar(c).strip() for c in linhas[0].strip().strip("|").split("|")]
    idx = next((i for i, c in enumerate(cabecalho) if c.startswith("frase")), None)
    if idx is None:
        return None
    celulas = (l.strip().strip("|").split("|") for l in linhas_de_tabela(corpo))
    return {chave_da_frase(c[idx]) for c in celulas if len(c) > idx}


def linhas_de_tabela(corpo):
    linhas = [l for l in (corpo or "").splitlines() if l.strip().startswith("|")]
    return [l for l in linhas[1:] if not re.fullmatch(r"[\s|:-]+", l)]


def subsecao(texto, secao_pai, titulo):
    return secao(secao(texto, secao_pai) or "", titulo, nivel=3)


def itens_de_atencao(texto):
    corpo = secao(texto, "Verificacao") or ""
    itens, dentro = 0, False
    for linha in corpo.splitlines():
        ln = normalizar(linha).strip()
        if ln.startswith("**atencao"):
            dentro = True
            continue
        if dentro and (ln.startswith("**") or ln.startswith("#")):
            break
        if dentro and re.match(r"^[-*]\s+\S", linha) and not ln.startswith(("- nada", "* nada")):
            itens += 1
    return itens


# Campos do frontmatter que cada estagio depois do Plan escreve (o Plan escreve todos).
CAMPOS_DO_ESTAGIO = {
    "design": ("estagio",),
    "build": ("estagio",),
    "verify": ("estagio",),
    "ship": ("status", "estagio"),
    "close": ("status",),  # concluida_em: conferir_close, que vale tambem na nota inteira
}


def conferir_frontmatter(fm, so=None):
    """Com `so` depois do Plan, so os campos que esse estagio escreve (CAMPOS_DO_ESTAGIO)."""
    problemas = []
    if so not in (None, "plan"):
        campos = CAMPOS_DO_ESTAGIO[so]
        if "status" in campos and fm.get("status") not in STATUS:
            problemas.append("frontmatter: status fora da lista")
        if "estagio" in campos and fm.get("estagio") not in ESTAGIOS_NOVOS:
            problemas.append("frontmatter: estagio fora da lista")
        return problemas
    if not fm.get("id"):
        problemas.append("frontmatter: falta id")
    if fm.get("status") not in STATUS:
        problemas.append("frontmatter: status fora da lista")
    if fm.get("tipo") not in TIPOS:
        problemas.append("frontmatter: tipo fora da lista")
    if fm.get("tamanho") not in TAMANHOS:
        problemas.append("frontmatter: tamanho fora da lista")
    if fm.get("estagio") not in ESTAGIOS_NOVOS:
        problemas.append("frontmatter: estagio fora da lista")
    return problemas


def conferir_plan(texto, fm):
    if not tem_spec(fm):
        return []
    problemas = []
    if checar_dod(texto) < len(CATEGORIAS_DOD):
        problemas.append("plan: Definicao de pronto sem as 5 categorias (frase ou 'nao se aplica - motivo')")
    if not checar_contrato(texto, fm):
        problemas.append("plan: Contrato sem C1")
    incompletos = itens_nao_preenchidos(secao(texto, "Contrato"), CONTRATO_RE)
    if incompletos:
        problemas.append("plan: Contrato com %d item(ns) nao preenchido(s)" % incompletos)
    if not checar_prova(texto, fm):
        problemas.append("plan: Prova com dado real vazia")
    return problemas


def conferir_design(texto, fm):
    if secao(texto, "Design") is None:
        return ["design: falta a secao Design"]
    problemas = []
    etapas = [l for l in (subsecao(texto, "Design", "Etapas") or "").splitlines() if ETAPA_RE.match(l)]
    if not etapas:
        problemas.append("design: Etapas vazias")
    elif len(etapas) > MAX_ETAPAS:
        problemas.append("design: %d etapas (maximo %d)" % (len(etapas), MAX_ETAPAS))
    incompletas = itens_nao_preenchidos(subsecao(texto, "Design", "Etapas"), ETAPA_RE)
    if incompletas:
        problemas.append("design: %d etapa(s) nao preenchida(s)" % incompletas)
    if tem_spec(fm):
        coluna = coluna_frase(subsecao(texto, "Design", "Plano de testes"))
        if coluna is None:
            problemas.append("design: Plano de testes sem a coluna Frase")
        else:
            sem_linha = [f for f in frases_dod(texto) if chave_da_frase(f) not in coluna]
            if sem_linha:
                problemas.append("design: %d frase(s) da Definicao de pronto sem linha com a mesma frase no "
                                 "Plano de testes" % len(sem_linha))
    return problemas


def conferir_verify(texto, fm):
    n = itens_de_atencao(texto)
    if n > MAX_ATENCAO:
        return ["verify: %d itens de Atencao (maximo %d no PR; o excedente vai para a nota)" % (n, MAX_ATENCAO)]
    return []


def conferir_ship(texto, fm):
    entrega = normalizar(secao(texto, "Entrega") or "")
    if not fm.get("pr") and "publicada no commit" not in entrega:
        return ["ship: sem PR no frontmatter e sem 'publicada no commit' na Entrega"]
    return []


def conferir_close(texto, fm):
    problemas = []
    if fm.get("status") != "concluida":
        problemas.append("close: status nao e concluida")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(fm.get("concluida_em") or "")):
        problemas.append("close: concluida_em ausente ou fora do formato AAAA-MM-DD")
    return problemas


CONFERENCIAS = {
    "plan": conferir_plan,
    "design": conferir_design,
    "verify": conferir_verify,
    "ship": conferir_ship,
    "close": conferir_close,
}


def conferir(texto, estagio=None, so=None):
    """Lista de problemas da nota ate o estagio (padrao: o estagio da propria nota).

    Com `so`, confere so o que esse estagio escreve: a propria secao, a propria linha do Registro e os
    skips dela. E o modo do estagio que conclui: ele nunca recebe problema de estagio anterior para
    corrigir (mudar o Plan e mudar o QUE).
    """
    fm = parse_frontmatter(texto)
    problemas = conferir_frontmatter(fm, so)
    registro = parse_registro(texto)
    if so:
        feitos = [so]
        registro = {e: r for e, r in registro.items() if e == so}
    else:
        estagio = estagio or estagio_da_nota(fm)
        if estagio not in ESTAGIOS:
            return problemas
        # O estagio atual e os que tem linha no Registro. A mae de epico vai do Plan ao Close.
        feitos = [e for e in ESTAGIOS
                  if e == estagio or (e in registro and ESTAGIOS.index(e) < ESTAGIOS.index(estagio))]
    for est in feitos:
        titulo = SECAO_DO_ESTAGIO.get(est)
        if titulo and est != "design" and secao(texto, titulo) is None:
            problemas.append("%s: falta a secao %s" % (est, titulo))
        reg = registro.get(est)
        if reg is None:
            problemas.append("%s: falta a linha no Registro de etapas" % est)
        elif not reg["valida"]:
            problemas.append("%s: linha do Registro fora do formato (%s)" % (est, ", ".join(reg["problemas"])))
        if est in CONFERENCIAS:
            problemas.extend(CONFERENCIAS[est](texto, fm))
    sem_motivo = skips_sem_motivo_na_nota(texto, registro)
    if sem_motivo:
        problemas.append("registro: %d skip(s) sem motivo" % sem_motivo)
    return problemas


def main(argv=None):
    parser = argparse.ArgumentParser(description="Confere se uma nota de task esta bem formada.")
    parser.add_argument("nota")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--estagio", choices=ESTAGIOS, help="confere ate este estagio")
    grupo.add_argument("--so", choices=ESTAGIOS, help="confere so o que este estagio escreve")
    args = parser.parse_args(argv)
    try:
        with open(args.nota, encoding="utf-8") as f:
            texto = f.read()
    except OSError as erro:
        print("conferir_nota: nao foi possivel ler a nota (%s)" % erro.strerror, file=sys.stderr)
        return 2
    problemas = conferir(texto, args.estagio, args.so)
    for p in problemas:
        print(p)
    print("conferir_nota: ok" if not problemas else "conferir_nota: %d problemas" % len(problemas))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
