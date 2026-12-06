#!/usr/bin/env python3
"""Confere se uma nota de task esta bem formada ate o estagio dela.

Uso:
    python scripts/conferir_nota.py <nota.md> [--estagio plan|design|build|verify|ship|close]

Sem --estagio, vale o estagio da nota: `close` quando `status: concluida`, senao o campo `estagio`.
Cada estagio confere o que ele e os anteriores escrevem na nota.

Saida: uma linha por problema e a linha final `conferir_nota: ok` ou `conferir_nota: <N> problemas`.
Codigo de saida: 0 sem problema, 1 com problema, 2 erro de uso. Nenhum texto da nota vai para a
saida (LGPD): so o nome de cada conferencia.

Usa as mesmas regras de leitura do scripts/metricas.py. Somente biblioteca padrao.
"""

import argparse
import re
import sys

from metricas import (
    CATEGORIAS_DOD,
    ESTAGIOS_NOVOS,
    SECAO_DO_ESTAGIO,
    checar_contrato,
    checar_dod,
    checar_prova,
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
ETAPA_RE = re.compile(r"^\s*(?:[-*]\s*\[alterada[^\]]*\]\s*)?\d+\.\s+\S")


def estagio_da_nota(fm):
    if fm.get("status") == "concluida":
        return "close"
    return fm.get("estagio")


def tem_spec(fm):
    """Nota com Definicao de pronto e Contrato: nao e investigacao, decisao nem mapa."""
    return fm.get("tipo") not in ("investigacao", "decisao") and fm.get("tamanho") != "mapa"


def frases_dod(texto):
    corpo = secao(texto, "Definicao de pronto") or ""
    return [l for l in corpo.splitlines() if FRASE_RE.match(l) and "..." not in l]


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
        if dentro and re.match(r"^[-*]\s+\S", ln) and not ln.startswith(("- nada", "* nada")):
            itens += 1
    return itens


def conferir_frontmatter(fm):
    problemas = []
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
    if tem_spec(fm):
        testes = linhas_de_tabela(subsecao(texto, "Design", "Plano de testes"))
        frases = frases_dod(texto)
        if len(testes) < len(frases):
            problemas.append("design: Plano de testes com %d linhas para %d frases" % (len(testes), len(frases)))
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
    if fm.get("status") != "concluida":
        return ["close: status nao e concluida"]
    return []


CONFERENCIAS = {
    "plan": conferir_plan,
    "design": conferir_design,
    "verify": conferir_verify,
    "ship": conferir_ship,
    "close": conferir_close,
}


def conferir(texto, estagio=None):
    """Lista de problemas da nota ate o estagio (padrao: o estagio da propria nota)."""
    fm = parse_frontmatter(texto)
    problemas = conferir_frontmatter(fm)
    estagio = estagio or estagio_da_nota(fm)
    if estagio not in ESTAGIOS:
        return problemas
    registro = parse_registro(texto)
    for est in ESTAGIOS[: ESTAGIOS.index(estagio) + 1]:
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
    parser.add_argument("--estagio", choices=ESTAGIOS)
    args = parser.parse_args(argv)
    try:
        with open(args.nota, encoding="utf-8") as f:
            texto = f.read()
    except OSError as erro:
        print("conferir_nota: nao foi possivel ler a nota (%s)" % erro.strerror, file=sys.stderr)
        return 2
    problemas = conferir(texto, args.estagio)
    for p in problemas:
        print(p)
    print("conferir_nota: ok" if not problemas else "conferir_nota: %d problemas" % len(problemas))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
