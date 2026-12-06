#!/usr/bin/env python3
"""Metricas das notas de task do fluxo Plan -> Design -> Build -> Verify -> Ship -> Close.

Uso:
    python scripts/metricas.py --config <arquivo.json> --mes AAAA-MM
        [--meses-anteriores N] --saida <pasta> [--sem-gh]

Le o vault (notas + historico git) e gera metricas-AAAA-MM.json e
metricas-AAAA-MM.md na pasta de saida. So le o vault: usa apenas comandos git
de leitura (log, cat-file, rev-parse) e nao escreve em nenhum lugar alem da
pasta de saida.

Regras de saida:
- so IDs e numeros: nenhum texto da nota vai para a saida (LGPD);
- indicador percentual com N < 10 vira contagem + lista de IDs.

Somente biblioteca padrao.
"""

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task-comum"))

from nota import (  # noqa: E402  regras de leitura da nota: fonte unica em task-comum/nota.py
    CAMPOS_REGISTRO,
    CATEGORIAS_DOD,
    CONCLUIDO_RE,
    ESTAGIOS_NOVOS,
    LINHA_REGISTRO_RE,
    LINK_RE,
    MODELOS,
    SECAO_DO_ESTAGIO,
    SKIP_CORPO_RE,
    checar_contrato,
    checar_dod,
    checar_prova,
    dividir_skips,
    linka_a_mae,
    normalizar,
    normalizar_secao,
    pais_da_fatia,
    parse_frontmatter,
    parse_linha_registro,
    parse_registro,
    secao,
    skip_tem_motivo,
    skips_sem_motivo_na_nota,
)

ORDEM_NOVA = ESTAGIOS_NOVOS + ["concluida"]
ROTULOS_ANTIGOS = ["nova", "implementada", "revisada", "concluida"]
ROTULOS = set(ORDEM_NOVA) | set(ROTULOS_ANTIGOS)
# Variantes do rotulo de revisao no fluxo antigo (conferidas no git log do vault):
# "revisao registrada" e "review registrado" (set-out/2026) e "revisada" (nov/2026) marcam
# uma rodada de revisao registrada na nota. "divergencias aceitas|respondidas" vem ANTES
# da revisao (resposta do implementador as divergencias) e nao e rodada: fica fora.
SINONIMOS_ROTULO = {"revisao": "revisada", "review": "revisada"}


REGRA_REVISAO_ANTIGA = (
    "rodada de revisao = commit '<ID>: revisada|revisao|review ...'; "
    "'divergencias' nao conta (vem antes da revisao)"
)
AVISO_INTERVALO = (
    "nao e tempo de trabalho: nem todo estagio ganha commit e os commits saem em rajada"
)
def rotulo_canonico(palavra):
    p = SINONIMOS_ROTULO.get(palavra.lower(), palavra.lower())
    return p if p in ROTULOS else None
N_MINIMO_PERCENTUAL = 10

ID_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,9}-\d{1,4}(?:-[A-Z0-9]{1,4})?\b")
COMMIT_ESTAGIO_RE = re.compile(r"^\s*([A-Z][A-Z0-9]{1,9}-\d{1,4}(?:-[A-Z0-9]{1,4})?):\s*([A-Za-z]+)")



# ---------------------------------------------------------------- utilidades


def parse_data_iso(texto):
    return datetime.fromisoformat(texto.strip())


def horas(delta):
    return round(delta.total_seconds() / 3600.0, 1)


def resumo_numerico(valores):
    if not valores:
        return None
    return {
        "mediana": round(statistics.median(valores), 1),
        "minimo": round(min(valores), 1),
        "maximo": round(max(valores), 1),
    }


def meses_analisados(mes, anteriores):
    ano, m = (int(x) for x in mes.split("-"))
    saida = []
    for i in range(anteriores + 1):
        a, mm = ano, m - i
        while mm <= 0:
            mm += 12
            a -= 1
        saida.append("%04d-%02d" % (a, mm))
    return saida


# ---------------------------------------------------------------- git (so leitura)


class Git:
    """Executa somente comandos git de leitura no repositorio do vault."""

    def __init__(self, pasta):
        self.pasta = pasta
        self.env = dict(os.environ)
        # nao deixa o git atualizar o index nem pegar lock
        self.env["GIT_OPTIONAL_LOCKS"] = "0"
        self.env["GIT_TERMINAL_PROMPT"] = "0"
        # caminho real: o git resolve link simbolico e nome curto do Windows; a pasta do config pode nao
        self.raiz = os.path.realpath(self.run("rev-parse", "--show-toplevel").strip())

    def run(self, *args):
        cmd = ["git", "-c", "core.quotepath=false", "-C", self.pasta] + list(args)
        res = subprocess.run(
            cmd, capture_output=True, env=self.env, check=False
        )
        if res.returncode != 0:
            raise RuntimeError("git falhou: %s" % " ".join(args[:2]))
        return res.stdout.decode("utf-8", errors="replace")

    def commits(self):
        """Todos os commits: (sha, data, assunto), do mais antigo ao mais novo."""
        saida = self.run("log", "--reverse", "--format=%H%x1f%cI%x1f%s")
        lista = []
        for linha in saida.splitlines():
            partes = linha.split("\x1f")
            if len(partes) == 3:
                lista.append((partes[0], parse_data_iso(partes[1]), partes[2]))
        return lista

    def historicos(self, pasta_rel, caminhos):
        """Historico de varias notas numa passada so (segue renomeacao dentro da pasta).

        caminhos: caminhos atuais (relativos a raiz do repositorio).
        Devolve {caminho_atual: [(sha, data, assunto, caminho_no_commit), ...]} do mais antigo ao mais novo.
        """
        saida = self.run(
            "log", "-M", "--name-status", "--format=%x1e%H%x1f%cI%x1f%s", "--", ":(top)" + pasta_rel
        )
        vivo = {c: c for c in caminhos}  # caminho no ponto atual da varredura -> caminho atual
        hist = {c: [] for c in caminhos}
        for bloco in saida.split(""):
            linhas = [l for l in bloco.splitlines() if l.strip()]
            if not linhas:
                continue
            partes = linhas[0].split("")
            if len(partes) != 3:
                continue
            sha, data, assunto = partes[0], parse_data_iso(partes[1]), partes[2]
            for linha in linhas[1:]:
                campos = linha.split("	")
                st = campos[0][:1]
                if st == "R" and len(campos) >= 3:
                    velho, novo = campos[1], campos[2]
                    if novo in vivo:
                        atual = vivo.pop(novo)
                        hist[atual].append((sha, data, assunto, novo))
                        vivo[velho] = atual
                elif len(campos) >= 2 and campos[1] in vivo:
                    atual = vivo[campos[1]]
                    if st == "D":
                        continue
                    hist[atual].append((sha, data, assunto, campos[1]))
                    if st == "A":
                        vivo.pop(campos[1])
        for c in hist:
            hist[c].reverse()
        return hist

    def conteudos(self, pedidos):
        """Le varios 'sha:caminho' de uma vez (git cat-file --batch)."""
        if not pedidos:
            return []
        entrada = "".join(p + "\n" for p in pedidos).encode("utf-8")
        res = subprocess.run(
            ["git", "-C", self.pasta, "cat-file", "--batch"],
            input=entrada, capture_output=True, env=self.env, check=False,
        )
        dados = res.stdout
        pos = 0
        saida = []
        for _ in pedidos:
            fim = dados.index(b"\n", pos)
            cabecalho = dados[pos:fim].decode("utf-8", errors="replace")
            pos = fim + 1
            if cabecalho.endswith("missing") or len(cabecalho.split()) < 3:
                saida.append(None)
                continue
            tamanho = int(cabecalho.split()[2])
            saida.append(dados[pos:pos + tamanho].decode("utf-8", errors="replace"))
            pos += tamanho + 1
        return saida


# ---------------------------------------------------------------- modelo


class Nota:
    def __init__(self, caminho_rel, texto):
        self.caminho = caminho_rel
        self.texto = texto
        self.fm = parse_frontmatter(texto)
        self.id = self.fm.get("id") if isinstance(self.fm.get("id"), str) else None
        self.tipo = normalizar(self.fm.get("tipo", "")) if isinstance(self.fm.get("tipo"), str) else ""
        self.registro = parse_registro(texto)
        self.historico = None  # lista de (sha, data, assunto, caminho)
        self.versoes = None    # textos, na mesma ordem do historico
        self.commits_id = []   # commits do vault que citam o ID: (sha, data, assunto, rotulo)
        pr = self.fm.get("pr", [])
        self.prs = [p for p in (pr if isinstance(pr, list) else [pr]) if p.startswith("http")]
        self.stem = os.path.splitext(os.path.basename(caminho_rel))[0]

    def rotulos(self, rotulo):
        return [c for c in self.commits_id if c[3] == rotulo]

    @property
    def fluxo(self):
        if self.registro or any(c[3] in ESTAGIOS_NOVOS for c in self.commits_id):
            return "novo"
        return "antigo"

    def concluida_em(self):
        """Data de conclusao: ultimo commit '<ID>: concluida' ou concluida_em do frontmatter."""
        c = self.rotulos("concluida")
        if c:
            return c[-1][1]
        v = self.fm.get("concluida_em")
        if isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            return datetime.fromisoformat(v + "T23:59:59")
        return None

    def criada_em(self):
        datas = [c[1] for c in self.commits_id]
        if self.historico:
            datas.append(self.historico[0][1])
        return min(datas) if datas else None


class Vault:
    def __init__(self, caminho_vault, pasta_tasks):
        self.git = Git(caminho_vault)
        base = os.path.join(caminho_vault, pasta_tasks)
        self.notas = []
        self.sem_id = 0
        for raiz, _dirs, arquivos in os.walk(base):
            for nome in arquivos:
                if not nome.endswith(".md"):
                    continue
                cheio = os.path.join(raiz, nome)
                with open(cheio, encoding="utf-8", errors="replace") as f:
                    texto = f.read()
                rel = os.path.relpath(os.path.realpath(cheio), self.git.raiz).replace("\\", "/")
                nota = Nota(rel, texto)
                if nota.id:
                    self.notas.append(nota)
                elif nota.fm:
                    self.sem_id += 1
        self.por_id = {n.id: n for n in self.notas}
        pasta_rel = os.path.relpath(os.path.realpath(base), self.git.raiz).replace("\\", "/")
        self._historicos = self.git.historicos(pasta_rel, [n.caminho for n in self.notas])
        self.por_stem = {normalizar(n.stem): n for n in self.notas}
        self._indexar_commits()

    def _indexar_commits(self):
        for sha, data, assunto in self.git.commits():
            m = COMMIT_ESTAGIO_RE.match(assunto)
            rotulo_id, rotulo = None, None
            if m and m.group(1) in self.por_id and rotulo_canonico(m.group(2)):
                rotulo_id, rotulo = m.group(1), rotulo_canonico(m.group(2))
            citados = set(t for t in ID_RE.findall(assunto) if t in self.por_id)
            for i in citados:
                self.por_id[i].commits_id.append((sha, data, "", rotulo if i == rotulo_id else None))

    def carregar_historicos(self, notas):
        """Le todas as versoes das notas pedidas numa chamada so do git cat-file."""
        faltam = [n for n in notas if n.historico is None]
        pedidos = []
        for n in faltam:
            n.historico = self._historicos.get(n.caminho, [])
            pedidos.extend("%s:%s" % (h[0], h[3]) for h in n.historico)
        textos = self.git.conteudos(pedidos)
        pos = 0
        for n in faltam:
            n.versoes = textos[pos:pos + len(n.historico)]
            pos += len(n.historico)


# ---------------------------------------------------------------- indicadores


def indicador(valor, ids, unidade="", detalhe=None, **extra):
    ind = {"valor": valor, "n": len(ids), "ids": sorted(ids), "unidade": unidade}
    if detalhe is not None:
        ind["detalhe"] = {k: detalhe[k] for k in sorted(detalhe)}
    ind.update(extra)
    return ind


def percentual(sim_ids, base_ids, **extra):
    """Percentual com a regra N < 10: abaixo disso, so contagem e IDs."""
    n = len(base_ids)
    ind = {"n": n, "ids": sorted(base_ids), "unidade": "%", "contagem": len(sim_ids), "ids_sim": sorted(sim_ids)}
    if n >= N_MINIMO_PERCENTUAL:
        ind["valor"] = round(100.0 * len(sim_ids) / n, 1)
    else:
        ind["valor"] = None
        ind["nota"] = "N < %d: sem percentual" % N_MINIMO_PERCENTUAL
    ind.update(extra)
    return ind


def no_mes(data, mes):
    return data is not None and data.strftime("%Y-%m") == mes


def tarefas_do_mes(vault, mes):
    ativas = []
    for n in vault.notas:
        if any(no_mes(c[1], mes) for c in n.commits_id):
            ativas.append(n)
            continue
        ce = n.fm.get("concluida_em")
        if isinstance(ce, str) and ce.startswith(mes):
            ativas.append(n)
    return ativas


def tempos_estagio(nota):
    """Horas por estagio pelos commits do vault.

    Fim do estagio = ultimo commit dele. So calcula o estagio S quando existem os dois
    commits consecutivos: o do estagio anterior na ordem (plan, design, build, verify,
    ship, concluida) e o de S. O plan nunca tem estagio anterior, entao nao entra.
    Nao e tempo de trabalho: e o intervalo entre registros no vault.
    """
    fins = {}
    for e in ORDEM_NOVA:
        cs = nota.rotulos(e)
        if cs:
            fins[e] = cs[-1][1]
    tempos = {}
    for anterior, e in zip(ORDEM_NOVA, ORDEM_NOVA[1:]):
        if anterior in fins and e in fins:
            d = horas(fins[e] - fins[anterior])
            if d >= 0:
                tempos[e] = d
    return tempos


def estagios_sem_commit(nota):
    """Estagios do Registro sem commit '<ID>: <estagio>' (close -> concluida).

    Fatia de epico (`pai:` no frontmatter) herda o Plan da nota-mae: o plan dela nao pede commit proprio.
    """
    fatia = bool(pais_da_fatia(nota.fm))
    return sorted(
        est for est in nota.registro
        if not (est == "plan" and fatia) and not nota.rotulos("concluida" if est == "close" else est)
    )


def cobertura_commits(nota):
    """True se cada estagio do Registro tem commit proprio ou herdado (ver estagios_sem_commit)."""
    if not nota.registro:
        return None
    return not estagios_sem_commit(nota)


def maes(vault, nota):
    """Notas-mae da fatia que existem na pasta das tasks (pelo link de `pai:`)."""
    alvos = {normalizar(l.strip().split("/")[-1]) for p in pais_da_fatia(nota.fm) for l in LINK_RE.findall(p)}
    return [vault.por_stem[a] for a in sorted(alvos) if a in vault.por_stem]


def estagios_repetidos(nota):
    """Commits a mais do mesmo estagio (retrabalho)."""
    rotulos = ESTAGIOS_NOVOS if nota.fluxo == "novo" else ["revisada"]
    return sum(max(0, len(nota.rotulos(r)) - 1) for r in rotulos)


def contrato_alterado(nota):
    """Primeiro estagio em que Contrato ou Definicao de pronto mudou depois do ultimo commit '<ID>: design'.

    Devolve None (sem commit de design ou sem historico), "" (nao mudou) ou o rotulo do commit.
    """
    designs = nota.rotulos("design")
    if not designs or not nota.historico:
        return None
    data_design = designs[-1][1]
    sha_design = designs[-1][0]
    idx = None
    for i, h in enumerate(nota.historico):
        if h[0] == sha_design or h[1] <= data_design:
            idx = i
        if h[0] == sha_design:
            break
    if idx is None or nota.versoes[idx] is None:
        return None
    base = nota.versoes[idx]
    ref = (normalizar_secao(secao(base, "Contrato")), normalizar_secao(secao(base, "Definicao de pronto")))
    for i in range(idx + 1, len(nota.historico)):
        v = nota.versoes[i]
        if v is None:
            continue
        atual = (normalizar_secao(secao(v, "Contrato")), normalizar_secao(secao(v, "Definicao de pronto")))
        if atual != ref:
            m = COMMIT_ESTAGIO_RE.match(nota.historico[i][2])
            rot = rotulo_canonico(m.group(2)) if m and m.group(1) == nota.id else None
            return rot or "outro"
    return ""


def paradas(nota):
    """Entradas em status bloqueada no historico, por estagio no momento (o motivo em texto nao sai)."""
    if not nota.versoes:
        return []
    saida = []
    anterior = None
    for i, v in enumerate(nota.versoes):
        if v is None:
            continue
        fm = parse_frontmatter(v)
        st = normalizar(fm.get("status", "")) if isinstance(fm.get("status"), str) else ""
        if st == "bloqueada" and anterior != "bloqueada":
            est = fm.get("estagio") if isinstance(fm.get("estagio"), str) else ""
            est = normalizar(est)
            saida.append((nota.historico[i][1], est if est in ESTAGIOS_NOVOS else "desconhecido"))
        anterior = st
    return saida


def autonoma(nota):
    """True se foi do Build ao Ship sem bloqueada; None se nao passou pelos dois."""
    builds, ships = nota.rotulos("build"), nota.rotulos("ship")
    if not builds or not ships:
        return None
    ini, fim = builds[0][1], ships[-1][1]
    for data, _est in paradas(nota):
        if ini <= data <= fim:
            return False
    return True


# ---------------------------------------------------------------- PR via gh


def consultar_pr(url, repos):
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/pull/(\d+)", url)
    if not m:
        return {"estado": "url invalida"}
    if repos and m.group(1).lower() not in {r.lower() for r in repos}:
        return {"estado": "fora da config"}
    try:
        res = subprocess.run(
            ["gh", "pr", "view", url, "--json", "createdAt,mergedAt,commits,reviews,statusCheckRollup"],
            capture_output=True, check=False, timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {"estado": "indisponivel"}
    if res.returncode != 0:
        return {"estado": "indisponivel"}
    try:
        dados = json.loads(res.stdout.decode("utf-8", errors="replace"))
    except ValueError:
        return {"estado": "indisponivel"}
    criado = parse_data_iso(dados["createdAt"].replace("Z", "+00:00"))
    depois = 0
    for c in dados.get("commits") or []:
        d = c.get("committedDate")
        if d and parse_data_iso(d.replace("Z", "+00:00")) > criado:
            depois += 1
    changes = sum(1 for r in dados.get("reviews") or [] if r.get("state") == "CHANGES_REQUESTED")
    ci_vermelho = any(
        (c.get("conclusion") or c.get("state") or "").upper() in ("FAILURE", "ERROR", "TIMED_OUT")
        for c in dados.get("statusCheckRollup") or []
    )
    return {
        "estado": "ok",
        "merged_at": dados.get("mergedAt"),
        "commits_depois_da_abertura": depois,
        "changes_requested": changes,
        "ci_vermelho": ci_vermelho,
    }


# ---------------------------------------------------------------- mesmas definicoes do confianca.py
#
# Copia das regras do painel de confianca do vault (`.scripts/confianca.py`), para os dois darem o
# mesmo numero no mesmo recorte. Nao mude aqui sem mudar la (e vice-versa).
# Recorte: notas da pasta de concluidas, pela `concluida_em`; epico, mapa e decisao (formato novo) ficam fora.
# Formato: nota com a chave `estagio` no frontmatter = novo; sem ela = antigo.

CONF_ORIGEM_ID = r'^[A-Z]{3}-\d{3}(-[A-Z0-9]+)*$'
CONF_ORIGEM_TEXTOS = ('anterior ao fluxo', 'externa')  # ORIGEM_TEXTOS do vault-check.py
CONF_REVISAO_LINHA = r'^Resultado da revisao: corrigir agora (\d+) · opcionais \d+ · descartados \d+ · modo (unica|pipeline)$'
CONF_EXEC_LINHA = r'^Resultado do exec: precisa de decisao (\d+) · so registro (\d+) · decisoes do coder (\d+)$'
CONF_VERIFY_LINHA = (r'^- verify: concluido em \d{4}-\d{2}-\d{2} · modo (leve|completo) · rodadas \d+ · bloqueantes (\d+)'
                     r' · atencao \d+ · refutados \d+ · skips: \S.*$')
CONF_BUILD_LINHA = (r'^- build: concluido em \d{4}-\d{2}-\d{2} · modelo \S+ · rodadas \d+ · desvios (\d+)'
                    r' · falhas esperadas \d+ · skips: \S.*$')
CONF_COMMIT_ANTIGO = r'^(\S+): (nova task|PR aberto|publicada)\b'
CONF_INICIO_ANTIGO = ('nova task',)
CONF_COMMIT_NOVO = r'^(\S+): (plan|design|ship)$'
CONF_INICIO_NOVO = ('plan', 'design')
MARCA_CONFIANCA = "(mesma definicao do confianca.py)"


def conf_commits(git, ramo):
    """{'antigo': (inicio, fim), 'novo': (inicio, fim)}, cada um {id: data do primeiro commit} (data de autor)."""
    saida = git.run("log", ramo, "--reverse", "--date=iso-strict", "--format=%ad%x09%s")
    commits = {"antigo": ({}, {}), "novo": ({}, {})}
    for linha in saida.splitlines():
        data, _, assunto = linha.partition("\t")
        for formato, regex, inicios in (("antigo", CONF_COMMIT_ANTIGO, CONF_INICIO_ANTIGO),
                                        ("novo", CONF_COMMIT_NOVO, CONF_INICIO_NOVO)):
            m = re.match(regex, assunto)
            if m:
                inicio, fim = commits[formato]
                alvo = inicio if m.group(2) in inicios else fim
                alvo.setdefault(m.group(1), datetime.fromisoformat(data))
    return commits


def conf_secao(texto, titulo):
    m = re.search(r'^## %s[ \t]*$(.*?)(?=^## |\Z)' % titulo, texto, re.S | re.M)
    return [l.strip() for l in m.group(1).split('\n')] if m else []


def conf_primeira(linhas, regex):
    for l in linhas:
        m = re.match(regex, l)
        if m:
            return m
    return None


def conf_valor(fm, chave):
    """str(fm.get(chave) or '') do confianca.py; chave vazia no parser minimo vira [] e conta como vazia."""
    v = fm.get(chave)
    if v in (None, [], ""):
        return ""
    return str(v)


def conf_conteiner(fm):
    """Nota-conteiner (epico, mapa ou decisao): fica fora da conta."""
    return conf_valor(fm, "tamanho") in ("epico", "mapa") or conf_valor(fm, "tipo") == "decisao"


def conf_ler_tarefas(pasta_concluidas, commits):
    """Tasks concluidas no formato do confianca.py (lista de dicts), ignoradas e fora da conta."""
    tarefas, ignoradas, fora = [], 0, 0
    if not os.path.isdir(pasta_concluidas):
        return tarefas, ignoradas, fora
    for nome in sorted(os.listdir(pasta_concluidas)):
        if not nome.endswith(".md"):
            continue
        with open(os.path.join(pasta_concluidas, nome), encoding="utf-8-sig") as f:
            texto = f.read().replace("\r\n", "\n")
        fm = parse_frontmatter(texto)
        valor = conf_valor(fm, "concluida_em")
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', valor):
            ignoradas += 1
            continue
        try:
            concluida = date.fromisoformat(valor)
        except ValueError:
            ignoradas += 1
            continue
        tid = conf_valor(fm, "id")
        novo = "estagio" in fm
        if novo:
            if conf_conteiner(fm):
                fora += 1
                continue
            registro = conf_secao(texto, "Registro de etapas")
            ver = conf_primeira(registro, CONF_VERIFY_LINHA)
            bld = conf_primeira(registro, CONF_BUILD_LINHA)
            corrigir_agora = int(ver.group(2)) if ver else None
            divergencias = int(bld.group(1)) if bld else None
        else:
            rev = conf_primeira(conf_secao(texto, "Revisao"), CONF_REVISAO_LINHA)
            exe = conf_primeira(conf_secao(texto, "Decisoes tomadas"), CONF_EXEC_LINHA)
            corrigir_agora = int(rev.group(1)) if rev else None
            divergencias = int(exe.group(1)) + int(exe.group(2)) if exe else None
        inicio, fim = commits["novo" if novo else "antigo"]
        h = None
        if tid in inicio and tid in fim and fim[tid] >= inicio[tid]:
            h = (fim[tid] - inicio[tid]).total_seconds() / 3600
        tarefas.append({
            "id": tid, "concluida": concluida, "formato": "novo" if novo else "antigo",
            "fix": conf_valor(fm, "tipo") == "fix", "origem": conf_valor(fm, "origem"),
            "corrigir_agora": corrigir_agora, "divergencias": divergencias, "horas": h,
        })
    return tarefas, ignoradas, fora


def conf_metricas(tarefas):
    """Os quatro indicadores do painel de confianca para um grupo de tasks."""
    rev = {t["id"]: t["corrigir_agora"] for t in tarefas if t["corrigir_agora"] is not None}
    div = {t["id"]: t["divergencias"] for t in tarefas if t["divergencias"] is not None}
    hrs = {t["id"]: round(t["horas"], 1) for t in tarefas if t["horas"] is not None}
    hrs_brutas = [t["horas"] for t in tarefas if t["horas"] is not None]
    fixes = [t for t in tarefas if t["fix"]]
    com_origem = [t for t in fixes if t["origem"]]
    escapes = [(t["id"], t["origem"]) for t in com_origem if re.match(CONF_ORIGEM_ID, t["origem"])]
    sem_dado_escapes = {
        "sem_origem": sorted(t["id"] for t in fixes if not t["origem"]),
        "anterior_ao_fluxo": sorted(t["id"] for t in com_origem if t["origem"] == "anterior ao fluxo"),
        "externa": sorted(t["id"] for t in com_origem if t["origem"] == "externa"),
        "origem_invalida": sorted(t["id"] for t in com_origem
                                  if t["origem"] not in CONF_ORIGEM_TEXTOS and not re.match(CONF_ORIGEM_ID, t["origem"])),
    }
    ids = [t["id"] for t in tarefas]
    return {
        "concluidas": indicador(len(tarefas), ids, "tasks"),
        "revisao_sem_bloqueante": percentual(
            [i for i, v in rev.items() if v == 0], list(rev), definicao=MARCA_CONFIANCA,
            nota="Y = concluidas com o dado da revisao (bloqueantes da linha verify ou corrigir agora)"),
        "divergencias_por_task": indicador(
            round(statistics.mean(div.values()), 1) if div else None, list(div), "media", detalhe=div,
            definicao=MARCA_CONFIANCA,
            nota="desvios da linha build (novo) ou precisa de decisao + so registro (antigo)"),
        "horas_do_inicio_ao_pr": indicador(
            {"mediana": round(statistics.median(hrs_brutas), 1), "minimo": round(min(hrs_brutas), 1),
             "maximo": round(max(hrs_brutas), 1)} if hrs_brutas else None, list(hrs), "h", detalhe=hrs,
            definicao=MARCA_CONFIANCA,
            nota="1o commit '<ID>: plan|design' ate o 1o '<ID>: ship' (novo); 1o 'nova task' ate o 1o "
                 "'PR aberto|publicada' (antigo); mensagem exata, data de autor, ramo do config"),
        "escapes": indicador(
            len(escapes), sorted({f for f, _o in escapes}), "fixes",
            pares=[[f, o] for f, o in sorted(escapes)], origens=sorted({o for _f, o in escapes}),
            fixes_no_recorte=len(fixes), sem_dado=sem_dado_escapes, definicao=MARCA_CONFIANCA,
            nota="fix concluido no recorte com `origem` = ID de task conta como escape daquela task; "
                 "sem origem, `anterior ao fluxo` e `externa` ficam fora da conta"),
        "sem_dado": {
            "revisao": len(tarefas) - len(rev), "exec": len(tarefas) - len(div),
            "horas_ate_o_pr": len(tarefas) - len(hrs), "escapes": len(fixes) - len(com_origem),
        },
    }


# ---------------------------------------------------------------- calculo por mes


def calcular_mes(vault, mes, config, usar_gh, cache_pr, conf_tarefas):
    ativas = tarefas_do_mes(vault, mes)
    vault.carregar_historicos(ativas)
    resultado = {"mes": mes, "confianca": {}, "fluxo_novo": {}, "fluxo_antigo": {}}

    # --- mesmas definicoes do confianca.py: tasks concluidas no mes (novo + antigo somados)
    do_mes = [t for t in conf_tarefas if t["concluida"].strftime("%Y-%m") == mes]
    conf = conf_metricas(do_mes)
    conf["por_formato"] = {
        f: {k: v for k, v in conf_metricas([t for t in do_mes if t["formato"] == f]).items()
            if k in ("concluidas", "horas_do_inicio_ao_pr", "divergencias_por_task")}
        for f in ("novo", "antigo")
    }
    resultado["confianca"] = conf
    origens_escape = set(conf["escapes"]["origens"])

    # fluxo novo com o recorte do confianca.py: epico, mapa e decisao sao conteineres e ficam fora
    conteineres = [n for n in ativas if n.fluxo == "novo" and conf_conteiner(n.fm)]
    novas = [n for n in ativas if n.fluxo == "novo" and not conf_conteiner(n.fm)]
    antigas = [n for n in ativas if n.fluxo == "antigo"]
    resultado["fluxo_novo"]["tasks"] = indicador(len(novas), [n.id for n in novas], "tasks")
    resultado["fluxo_novo"]["fora_da_conta"] = indicador(
        len(conteineres), [n.id for n in conteineres], "notas",
        nota="epico, mapa e decisao: mesmo recorte do confianca.py",
    )
    resultado["fluxo_antigo"]["tasks"] = indicador(len(antigas), [n.id for n in antigas], "tasks")

    # --- fluxo novo
    g = {"A": {}, "B": {}, "C": {}, "D": {}}

    # A. A nota acertou?
    alt, base_alt = {}, []
    for n in novas:
        r = contrato_alterado(n)
        if r is None:
            continue
        base_alt.append(n.id)
        if r:
            alt[n.id] = r
    g["A"]["contrato_ou_dod_alterado_apos_design"] = percentual(
        list(alt), base_alt, estagio_da_alteracao=alt
    )
    par_por_motivo, par_ids = {}, {}
    for n in novas:
        ps = paradas(n)
        if ps:
            par_ids[n.id] = len(ps)
        for _d, est in ps:
            par_por_motivo[est] = par_por_motivo.get(est, 0) + 1
    g["A"]["paradas_bloqueada"] = indicador(
        sum(par_ids.values()), list(par_ids), "paradas", detalhe=par_ids,
        por_estagio=par_por_motivo,
        nota="motivo = estagio no momento da parada; o texto do motivo nao sai (LGPD)",
    )

    # B. O fluxo andou bem?
    cob_base = [n for n in novas if n.registro]
    plan_herdado = [n for n in cob_base
                    if "plan" in n.registro and pais_da_fatia(n.fm) and not n.rotulos("plan")]
    g["B"]["cobertura_commits_estagio"] = percentual(
        [n.id for n in cob_base if cobertura_commits(n)], [n.id for n in cob_base],
        sem_cobertura={n.id: estagios_sem_commit(n) for n in cob_base if not cobertura_commits(n)},
        plan_herdado=sorted(n.id for n in plan_herdado),
        maes_sem_commit_plan=sorted({m.id for n in plan_herdado for m in maes(vault, n) if not m.rotulos("plan")}),
        nota="tasks com commit '<ID>: <estagio>' de todos os estagios que o Registro da nota tem; "
             "fatia de epico herda o plan da nota-mae (mae sem commit de plan sai em maes_sem_commit_plan)",
    )
    por_estagio = {}
    for e in ORDEM_NOVA[1:]:
        vals = {}
        for n in novas:
            t = tempos_estagio(n)
            cs = n.rotulos(e)
            if e in t and cs and no_mes(cs[-1][1], mes):
                vals[n.id] = t[e]
        por_estagio[e] = indicador(
            resumo_numerico(list(vals.values())), list(vals), "h", detalhe=vals,
            nota="so entre o commit do estagio anterior e o deste, quando os dois existem; " + AVISO_INTERVALO,
        )
    g["B"]["tempo_por_estagio_horas"] = por_estagio
    rep = {n.id: estagios_repetidos(n) for n in novas}
    rep = {k: v for k, v in rep.items() if v > 0}
    g["B"]["retrabalho_estagio_repetido"] = indicador(sum(rep.values()), list(rep), "commits a mais", detalhe=rep)
    for e in ("build", "verify"):
        rod = {n.id: n.registro[e]["campos"]["rodadas"] for n in novas
               if e in n.registro and isinstance(n.registro[e]["campos"].get("rodadas"), int)}
        g["B"]["rodadas_%s" % e] = indicador(resumo_numerico(list(rod.values())), list(rod), "rodadas", detalhe=rod)
    aut_base, aut_sim = [], []
    for n in novas:
        ships = n.rotulos("ship")
        if not ships or not no_mes(ships[-1][1], mes):
            continue
        a = autonoma(n)
        if a is None:
            continue
        aut_base.append(n.id)
        if a:
            aut_sim.append(n.id)
    g["B"]["autonomia_build_ship"] = percentual(aut_sim, aut_base)
    prs = {}
    if usar_gh:
        for n in novas:
            for url in n.prs:
                if url not in cache_pr:
                    cache_pr[url] = consultar_pr(url, config.get("repositorios", []))
                prs.setdefault(n.id, []).append(cache_pr[url])
    pr_ids = sorted(prs)
    indisp = sorted(i for i, l in prs.items() if any(p["estado"] == "indisponivel" for p in l))
    fora = sorted(i for i, l in prs.items() if any(p["estado"] in ("fora da config", "url invalida") for p in l))
    ok = {i: [p for p in l if p["estado"] == "ok"] for i, l in prs.items()}
    g["B"]["pr"] = {
        "n": len(pr_ids), "ids": pr_ids,
        "estado": "nao consultado (--sem-gh)" if not usar_gh else "ok",
        "indisponivel": indisp,
        "fora_da_config": fora,
        "mergeados": sorted(i for i, l in ok.items() if l and all(p["merged_at"] for p in l)),
        "commits_depois_da_abertura": {i: sum(p["commits_depois_da_abertura"] for p in l) for i, l in ok.items() if l},
        "changes_requested": {i: sum(p["changes_requested"] for p in l) for i, l in ok.items() if l},
        "ci_vermelho": sorted(i for i, l in ok.items() if any(p["ci_vermelho"] for p in l)),
    }

    # C. O Verify acertou?
    bloq = {n.id: n.registro["verify"]["campos"]["bloqueantes"] for n in novas
            if "verify" in n.registro and isinstance(n.registro["verify"]["campos"].get("bloqueantes"), int)}
    depois = {}
    for i in bloq:
        motivos = []
        if i in g["B"]["pr"]["ci_vermelho"]:
            motivos.append("ci_vermelho")
        if g["B"]["pr"]["changes_requested"].get(i):
            motivos.append("changes_requested")
        if i in origens_escape:
            motivos.append("escape")
        if motivos:
            depois[i] = motivos
    g["C"]["problemas_depois_do_verify"] = indicador(
        len(depois), list(depois), "tasks", detalhe=depois,
        verify_sem_bloqueante=sorted(i for i in depois if bloq.get(i) == 0),
        nota="CI vermelho e CHANGES_REQUESTED (gh) e escape pelo campo origem de fix concluido no mes",
    )
    ref = {n.id: (n.registro["verify"]["campos"].get("refutados"), n.registro["verify"]["campos"].get("candidatos"))
           for n in novas if "verify" in n.registro}
    com_cand = {i: v for i, v in ref.items() if isinstance(v[1], int) and isinstance(v[0], int)}
    if com_cand:
        tot_c = sum(v[1] for v in com_cand.values())
        tot_r = sum(v[0] for v in com_cand.values())
        g["C"]["refutados_sobre_candidatos"] = indicador(
            {"refutados": tot_r, "candidatos": tot_c}, list(com_cand), "contagem",
            detalhe={i: "%d/%d" % (v[0], v[1]) for i, v in com_cand.items()},
        )
    else:
        g["C"]["refutados_sobre_candidatos"] = indicador(
            None, [], "contagem", nota="sem dado: campo candidatos ausente nas linhas verify"
        )
    at = {n.id: n.registro["verify"]["campos"]["atencao"] for n in novas
          if "verify" in n.registro and isinstance(n.registro["verify"]["campos"].get("atencao"), int)}
    g["C"]["atencao_por_task"] = indicador(resumo_numerico(list(at.values())), list(at), "itens", detalhe=at)

    # D. A nota esta bem formada?
    com_registro = [n for n in novas if n.registro]
    dod5 = [n.id for n in com_registro if checar_dod(n.texto) == 5]
    g["D"]["dod_5_categorias"] = percentual(dod5, [n.id for n in com_registro])
    c1 = [n.id for n in com_registro if checar_contrato(n.texto, n.fm)]
    g["D"]["contrato_valido"] = percentual(
        c1, [n.id for n in com_registro],
        regra="tem C1; ou tem pai: e cita um C<n> ou faz link para a nota-mae",
    )
    pv = {n.id: checar_prova(n.texto, n.fm) for n in com_registro}
    herdada = [n for n in com_registro if pv[n.id] == "herdada"]
    g["D"]["prova_com_dado_real"] = percentual(
        [i for i, v in pv.items() if v], [n.id for n in com_registro],
        herdada=sorted(n.id for n in herdada),
        maes_sem_prova=sorted({m.id for n in herdada for m in maes(vault, n) if not checar_prova(m.texto, m.fm)}),
        regra="prova na secao; ou fatia de epico (pai:) cuja secao aponta para a nota-mae",
    )
    linhas_ok = [n.id for n in com_registro if all(r["valida"] for r in n.registro.values())]
    invalidas = {n.id: sorted(e for e, r in n.registro.items() if not r["valida"]) for n in com_registro}
    invalidas = {k: v for k, v in invalidas.items() if v}
    g["D"]["registro_formato_valido"] = percentual(
        linhas_ok, [n.id for n in com_registro], estagios_invalidos=invalidas
    )
    sem_motivo = {n.id: skips_sem_motivo_na_nota(n.texto, n.registro) for n in com_registro}
    total_skips = {n.id: sum(r["n_skips"] for r in n.registro.values()) for n in com_registro}
    com_motivo = [i for i in sem_motivo if sem_motivo[i] == 0]
    g["D"]["skips_com_motivo"] = percentual(
        com_motivo, [n.id for n in com_registro],
        skips_sem_motivo={k: v for k, v in sem_motivo.items() if v},
        total_skips=sum(total_skips.values()),
        regra="skip do Registro sem motivo na linha nem no corpo da secao do estagio; conta por quantidade, "
              "estagio a estagio: skips sem motivo na linha - marcas 'skip: <motivo>' na secao",
    )
    resultado["fluxo_novo"]["grupos"] = g

    # --- fluxo antigo: so o que o confianca.py nao mede
    repa = {n.id: estagios_repetidos(n) for n in antigas}
    repa = {k: v for k, v in repa.items() if v > 0}
    resultado["fluxo_antigo"]["grupos"] = {
        "B": {
            "retrabalho_revisao_repetida": indicador(
                sum(repa.values()), list(repa), "commits a mais", detalhe=repa,
                tasks_com_revisao=len([n for n in antigas if n.rotulos("revisada")]),
                regra=REGRA_REVISAO_ANTIGA,
            ),
        }
    }
    return resultado


# ---------------------------------------------------------------- saida


def fmt(ind):
    """Texto curto de um indicador para a tabela."""
    if ind is None:
        return "-"
    if ind.get("unidade") == "%":
        if ind.get("valor") is None:
            return "%d de %d" % (ind["contagem"], ind["n"])
        return "%.1f%% (%d de %d)" % (ind["valor"], ind["contagem"], ind["n"])
    v = ind.get("valor")
    if v is None:
        return "- (N=%d)" % ind["n"]
    if isinstance(v, dict) and "mediana" in v:
        return "med %s (%s-%s; N=%d)" % (v["mediana"], v["minimo"], v["maximo"], ind["n"])
    if isinstance(v, dict):
        return " / ".join(str(x) for x in v.values()) + " (N=%d)" % ind["n"]
    return "%s (N=%d)" % (v, ind["n"])


def fmt_escapes(ind):
    """Como o confianca.py: "-" quando ha fix e nenhum tem `origem` (sem dado, nao zero escape)."""
    if ind["fixes_no_recorte"] and len(ind["sem_dado"]["sem_origem"]) == ind["fixes_no_recorte"]:
        return "- (sem dado: %d fixes sem origem)" % ind["fixes_no_recorte"]
    pares = ", ".join("%s <- %s" % (f, o) for f, o in ind["pares"])
    return "%d%s (fixes no recorte: %d)" % (ind["valor"], " (%s)" % pares if pares else "", ind["fixes_no_recorte"])


LINHAS_TABELA_CONFIANCA = [
    ("Concluidas no mes", lambda r: fmt(r["confianca"]["concluidas"])),
    ("C. Revisao sem bloqueante", lambda r: fmt(r["confianca"]["revisao_sem_bloqueante"])),
    ("C. Escapes", lambda r: fmt_escapes(r["confianca"]["escapes"])),
    ("A. Divergencias por task (media)", lambda r: fmt(r["confianca"]["divergencias_por_task"])),
    ("B. Horas do inicio ao PR", lambda r: fmt(r["confianca"]["horas_do_inicio_ao_pr"])),
    ("B. Horas do inicio ao PR - so fluxo novo",
     lambda r: fmt(r["confianca"]["por_formato"]["novo"]["horas_do_inicio_ao_pr"])),
    ("B. Horas do inicio ao PR - so fluxo antigo",
     lambda r: fmt(r["confianca"]["por_formato"]["antigo"]["horas_do_inicio_ao_pr"])),
]

LINHAS_TABELA_NOVO = [
    ("Tasks ativas", lambda r: r["fluxo_novo"]["tasks"]),
    ("A. Contrato/DoD alterado apos Design", lambda r: r["fluxo_novo"]["grupos"]["A"]["contrato_ou_dod_alterado_apos_design"]),
    ("A. Paradas (bloqueada)", lambda r: r["fluxo_novo"]["grupos"]["A"]["paradas_bloqueada"]),
    ("B. Cobertura dos commits de estagio", lambda r: r["fluxo_novo"]["grupos"]["B"]["cobertura_commits_estagio"]),
] + [
    ("B. Intervalo entre commits: %s (h)" % e,
     (lambda e: lambda r: r["fluxo_novo"]["grupos"]["B"]["tempo_por_estagio_horas"][e])(e))
    for e in ORDEM_NOVA[1:]
] + [
    ("B. Retrabalho (estagio repetido)", lambda r: r["fluxo_novo"]["grupos"]["B"]["retrabalho_estagio_repetido"]),
    ("B. Rodadas build", lambda r: r["fluxo_novo"]["grupos"]["B"]["rodadas_build"]),
    ("B. Rodadas verify", lambda r: r["fluxo_novo"]["grupos"]["B"]["rodadas_verify"]),
    ("B. Autonomia Build -> Ship", lambda r: r["fluxo_novo"]["grupos"]["B"]["autonomia_build_ship"]),
    ("C. Problemas depois do Verify", lambda r: r["fluxo_novo"]["grupos"]["C"]["problemas_depois_do_verify"]),
    ("C. Refutados / candidatos", lambda r: r["fluxo_novo"]["grupos"]["C"]["refutados_sobre_candidatos"]),
    ("C. Atencao por task", lambda r: r["fluxo_novo"]["grupos"]["C"]["atencao_por_task"]),
    ("D. DoD com 5 categorias", lambda r: r["fluxo_novo"]["grupos"]["D"]["dod_5_categorias"]),
    ("D. Contrato valido (C1, ou fatia que cita C<n>/a mae)", lambda r: r["fluxo_novo"]["grupos"]["D"]["contrato_valido"]),
    ("D. Prova com dado real", lambda r: r["fluxo_novo"]["grupos"]["D"]["prova_com_dado_real"]),
    ("D. Registro em formato valido", lambda r: r["fluxo_novo"]["grupos"]["D"]["registro_formato_valido"]),
    ("D. Skips com motivo (na linha do Registro ou na secao do estagio)", lambda r: r["fluxo_novo"]["grupos"]["D"]["skips_com_motivo"]),
]
LINHAS_TABELA_ANTIGO = [
    ("Tasks ativas", lambda r: r["fluxo_antigo"]["tasks"]),
    ("B. Retrabalho (revisao repetida)", lambda r: r["fluxo_antigo"]["grupos"]["B"]["retrabalho_revisao_repetida"]),
]


def fora_do_padrao(res):
    """Top 3 do mes: pontos = retrabalho + divergencias + paradas; desempate pelas horas do inicio ao PR.

    Divergencias e horas com a definicao do confianca.py (so tasks concluidas no mes tem esses dados)."""
    g = res["fluxo_novo"]["grupos"]
    ids = set(res["fluxo_novo"]["tasks"]["ids"])
    rep = g["B"]["retrabalho_estagio_repetido"].get("detalhe", {})
    desv = res["confianca"]["divergencias_por_task"].get("detalhe", {})
    par = g["A"]["paradas_bloqueada"].get("detalhe", {})
    hrs = res["confianca"]["horas_do_inicio_ao_pr"].get("detalhe", {})
    linhas = []
    for i in ids:
        pts = rep.get(i, 0) + desv.get(i, 0) + par.get(i, 0)
        linhas.append((pts, hrs.get(i, 0) or 0, i))
    linhas.sort(key=lambda x: (-x[0], -x[1], x[2]))
    return [
        {"id": i, "pontos": p, "retrabalho": rep.get(i, 0), "divergencias": desv.get(i),
         "paradas": par.get(i, 0), "horas_do_inicio_ao_pr": hrs.get(i)}
        for p, _t, i in linhas[:3] if p > 0 or hrs.get(i)
    ]


def gerar_markdown(dados):
    atual = dados["periodos"][0]
    meses = [p["mes"] for p in dados["periodos"]]
    g = atual["fluxo_novo"]["grupos"]
    conf = atual["confianca"]
    out = []
    out.append("# Metricas das notas de task - %s" % atual["mes"])
    out.append("")
    out.append("Gerado em %s por `scripts/metricas.py` (v%s). So IDs e numeros." % (dados["gerado_em"], dados["versao"]))
    out.append("Os indicadores servem para achar onde olhar. Nao sao meta.")
    out.append("")
    out.append("## Resumo")
    out.append("")
    hrs = conf["horas_do_inicio_ao_pr"]
    esc = conf["escapes"]
    resumo = [
        "- Concluidas no mes: %d; tasks com atividade: %d no fluxo novo, %d no fluxo antigo." % (
            conf["concluidas"]["n"], atual["fluxo_novo"]["tasks"]["n"], atual["fluxo_antigo"]["tasks"]["n"]),
        "- Horas do inicio ao PR %s: %s." % (
            MARCA_CONFIANCA,
            "mediana %s h, N=%d" % (hrs["valor"]["mediana"], hrs["n"]) if hrs["valor"] else "sem dado"),
        "- Revisao sem bloqueante %s: %s; divergencias por task: %s." % (
            MARCA_CONFIANCA, fmt(conf["revisao_sem_bloqueante"]),
            "-" if conf["divergencias_por_task"]["valor"] is None else conf["divergencias_por_task"]["valor"]),
        "- Escapes %s: %d (sem dado: %d fix sem origem, %d anterior ao fluxo, %d externa)." % (
            MARCA_CONFIANCA, esc["valor"], len(esc["sem_dado"]["sem_origem"]),
            len(esc["sem_dado"]["anterior_ao_fluxo"]), len(esc["sem_dado"]["externa"])),
        "- Retrabalho: %d tasks com estagio repetido; Contrato/DoD alterado apos Design: %s." % (
            g["B"]["retrabalho_estagio_repetido"]["n"], fmt(g["A"]["contrato_ou_dod_alterado_apos_design"])),
    ]
    out.extend(resumo[:5])
    out.append("")
    out.append("## Indicadores %s" % MARCA_CONFIANCA)
    out.append("")
    out.append("Mesmo recorte do painel de confianca: notas em Concluidas pela `concluida_em` no mes, fluxo novo e "
               "antigo somados; epico, mapa e decisao ficam fora. Cada indicador desta tabela usa a mesma "
               "definicao do `confianca.py`.")
    out.append("")
    out.append("| Indicador | " + " | ".join(meses) + " |")
    out.append("| --- | " + " | ".join("---" for _ in meses) + " |")
    for nome, f in LINHAS_TABELA_CONFIANCA:
        out.append("| %s | " % nome + " | ".join(f(p) for p in dados["periodos"]) + " |")
    out.append("")
    sd = conf["sem_dado"]
    out.append("Sem dado (%s): revisao %d · exec %d · horas ate o PR %d · escapes %d. Escapes fora da conta: "
               "sem origem %s; anterior ao fluxo %s; externa %s." % (
                   atual["mes"], sd["revisao"], sd["exec"], sd["horas_ate_o_pr"], sd["escapes"],
                   ", ".join(esc["sem_dado"]["sem_origem"]) or "-",
                   ", ".join(esc["sem_dado"]["anterior_ao_fluxo"]) or "-",
                   ", ".join(esc["sem_dado"]["externa"]) or "-"))
    out.append("")
    for titulo, linhas, nota in (
        ("Fluxo novo: mes x meses anteriores", LINHAS_TABELA_NOVO,
         "Tasks com atividade no mes (commit do vault com o ID ou `concluida_em` no mes); epico, mapa e decisao "
         "ficam fora, como no confianca.py. Fatia de epico herda da nota-mae o commit de plan e a Prova."),
        ("Fluxo antigo (linha de base): mes x meses anteriores", LINHAS_TABELA_ANTIGO,
         "Sem Registro: so o retrabalho (revisao repetida); horas e divergencias estao na tabela do confianca.py. "
         "Retrabalho: " + REGRA_REVISAO_ANTIGA + "."),
    ):
        out.append("## %s" % titulo)
        out.append("")
        if nota:
            out.append(nota)
            out.append("")
        out.append("| Indicador | " + " | ".join(meses) + " |")
        out.append("| --- | " + " | ".join("---" for _ in meses) + " |")
        for nome, f in linhas:
            out.append("| %s | " % nome + " | ".join(fmt(f(p)) for p in dados["periodos"]) + " |")
        out.append("")
    out.append("Formato: `med X (min-max; N)` para tempos e contagens; `k de N` quando N < %d (sem percentual)." % N_MINIMO_PERCENTUAL)
    out.append("")
    out.append("Intervalo entre commits: so entre o commit do estagio anterior e o dele, quando os dois existem; "
               + AVISO_INTERVALO + ".")
    out.append("")
    out.append("## 3 tasks mais fora do padrao (%s)" % atual["mes"])
    out.append("")
    out.append("Criterio: pontos = retrabalho (commits a mais do mesmo estagio) + divergencias + paradas (bloqueada). "
               "Empate: mais horas do inicio ao PR. Divergencias e horas %s: so existem para task concluida no mes."
               % MARCA_CONFIANCA)
    out.append("")
    top = dados["fora_do_padrao"]
    if top:
        out.append("| ID | Pontos | Retrabalho | Divergencias | Paradas | Horas do inicio ao PR |")
        out.append("| --- | --- | --- | --- | --- | --- |")
        for t in top:
            out.append("| %s | %d | %d | %s | %d | %s |" % (
                t["id"], t["pontos"], t["retrabalho"], "-" if t["divergencias"] is None else t["divergencias"],
                t["paradas"], "-" if t["horas_do_inicio_ao_pr"] is None else t["horas_do_inicio_ao_pr"]))
    else:
        out.append("Nenhuma task com pontos no mes.")
    out.append("")
    out.append("## IDs por indicador (%s)" % atual["mes"])
    out.append("")
    for chave in ("revisao_sem_bloqueante", "divergencias_por_task", "horas_do_inicio_ao_pr", "escapes"):
        ind = conf[chave]
        ids = ind.get("ids_sim", ind["ids"]) if ind.get("unidade") == "%" else ind["ids"]
        extra = " (de %d: %s)" % (ind["n"], ", ".join(ind["ids"]) or "-") if ind.get("unidade") == "%" else ""
        out.append("- %s %s: %s%s" % (chave, MARCA_CONFIANCA, ", ".join(ids) or "-", extra))
    for nome, f in LINHAS_TABELA_NOVO:
        ind = f(atual)
        ids = ind.get("ids_sim", ind.get("ids", [])) if ind.get("unidade") == "%" else ind.get("ids", [])
        extra = ""
        if ind.get("unidade") == "%":
            extra = " (de %d: %s)" % (ind["n"], ", ".join(ind["ids"]) or "-")
        out.append("- %s: %s%s" % (nome, ", ".join(ids) or "-", extra))
    pr = g["B"]["pr"]
    out.append("- B. PR (gh): %s; tasks com PR: %s; mergeados: %s; indisponivel: %s; fora da config: %s; CI vermelho: %s" % (
        pr["estado"], ", ".join(pr["ids"]) or "-", ", ".join(pr["mergeados"]) or "-",
        ", ".join(pr["indisponivel"]) or "-", ", ".join(pr["fora_da_config"]) or "-",
        ", ".join(pr["ci_vermelho"]) or "-"))
    cob, prova = g["B"]["cobertura_commits_estagio"], g["D"]["prova_com_dado_real"]
    out.append("- Fora da conta do fluxo novo (epico, mapa, decisao): %s" % (
        ", ".join(atual["fluxo_novo"]["fora_da_conta"]["ids"]) or "-"))
    out.append("- Heranca da fatia: plan herdado da mae: %s; mae sem commit de plan: %s; prova herdada: %s; "
               "mae sem prova: %s" % tuple(
                   ", ".join(ids) or "-" for ids in (cob["plan_herdado"], cob["maes_sem_commit_plan"],
                                                     prova["herdada"], prova["maes_sem_prova"])))
    out.append("")
    out.append("Detalhe completo (valores por ID): `metricas-%s.json`." % atual["mes"])
    out.append("")
    out.append("Gerado por script elaborado com suporte de IA - Revisado por [Nome do Responsavel]")
    out.append("")
    return "\n".join(out)


VERSAO = "2"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Metricas mensais das notas de task (so leitura no vault).")
    ap.add_argument("--config", required=True)
    ap.add_argument("--mes", required=True, help="AAAA-MM")
    ap.add_argument("--meses-anteriores", type=int, default=2)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--sem-gh", action="store_true", help="nao consulta PRs no GitHub")
    args = ap.parse_args(argv)

    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", args.mes):
        ap.error("--mes deve ser AAAA-MM")
    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)
    vault = Vault(config["vault"], config.get("pasta_tasks", "."))
    cache_pr = {}
    pasta_concl = os.path.join(config["vault"], config.get(
        "pasta_concluidas", os.path.join(config.get("pasta_tasks", "."), "Concluidas")))
    try:
        commits_conf = conf_commits(vault.git, config.get("ramo", "main"))
    except RuntimeError:
        # sem o git, as horas sairiam "sem dado" em tudo, como se faltasse dado nas notas
        print("ERRO: nao consegui ler o git do vault (ramo %r); relatorio nao gerado." % config.get("ramo", "main"))
        return 1
    conf_tarefas, conf_ignoradas, conf_fora = conf_ler_tarefas(pasta_concl, commits_conf)
    periodos = [
        calcular_mes(vault, m, config, not args.sem_gh, cache_pr, conf_tarefas)
        for m in meses_analisados(args.mes, args.meses_anteriores)
    ]
    dados = {
        "versao": VERSAO,
        "gerado_em": date.today().isoformat(),
        "mes": args.mes,
        "meses_anteriores": args.meses_anteriores,
        "notas_lidas": len(vault.notas),
        "notas_sem_id": vault.sem_id,
        "regras": {
            "n_minimo_percentual": N_MINIMO_PERCENTUAL,
            "notas_do_mes": "commit do vault com o ID no mes ou concluida_em no mes",
            "fluxo_novo": "epico, mapa e decisao fora da conta; fatia de epico herda da nota-mae o commit de plan "
                          "e a Prova; motivo do skip vale na linha do Registro ou na secao do estagio",
            "lgpd": "so IDs e numeros; nenhum texto de nota",
            "confianca": "indicadores marcados usam as definicoes do .scripts/confianca.py do vault; "
                         "recorte = concluidas pela concluida_em no mes",
        },
        "confianca_ignoradas_sem_concluida_em": conf_ignoradas,
        "confianca_fora_da_conta_epico_mapa_decisao": conf_fora,
        "periodos": periodos,
    }
    dados["fora_do_padrao"] = fora_do_padrao(periodos[0])

    os.makedirs(args.saida, exist_ok=True)
    base = os.path.join(args.saida, "metricas-%s" % args.mes)
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2, default=str)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(gerar_markdown(dados))
    print("gerado: %s.json e %s.md" % (base, base))
    return 0


if __name__ == "__main__":
    sys.exit(main())
