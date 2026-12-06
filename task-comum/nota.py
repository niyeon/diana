"""Leitura das notas de task do fluxo Plan -> Design -> Build -> Verify -> Ship -> Close.

Fonte unica das regras de leitura: o task-comum/conferir_nota.py e o scripts/metricas.py usam este
modulo. Fica em task-comum porque vai junto na instalacao das skills. Somente biblioteca padrao.
"""

import re
import unicodedata

ESTAGIOS_NOVOS = ["plan", "design", "build", "verify", "ship"]

LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")

# Campos de cada linha do Registro de etapas (template da spec).
# "opcionais" sao campos novos: linhas antigas sem eles continuam validas.
CAMPOS_REGISTRO = {
    "plan": {"obrigatorios": ["tipo", "tamanho", "prova"], "opcionais": [], "numericos": []},
    "design": {"obrigatorios": ["prototipos", "etapas"], "opcionais": [], "numericos": ["prototipos", "etapas"]},
    "build": {
        "obrigatorios": ["modelo", "rodadas", "desvios", "falhas esperadas"],
        "opcionais": [],
        "numericos": ["rodadas", "desvios", "falhas esperadas"],
    },
    "verify": {
        "obrigatorios": ["modo", "rodadas", "bloqueantes", "atencao", "refutados"],
        "opcionais": ["candidatos"],
        "numericos": ["rodadas", "bloqueantes", "atencao", "candidatos", "refutados"],
    },
    "ship": {"obrigatorios": ["ci", "licoes"], "opcionais": [], "numericos": ["licoes"]},
    "close": {
        "obrigatorios": ["merge em", "debitos criados", "debitos removidos"],
        "opcionais": [],
        "numericos": ["debitos criados", "debitos removidos"],
    },
}
MODELOS = {"sonnet", "opus", "fable", "haiku", "sessao"}
CATEGORIAS_DOD = ["feliz", "erro esperado", "repeticao", "limite", "acesso indevido"]

LINHA_REGISTRO_RE = re.compile(
    r"^\s*[-*]\s*(plan|design|build|verify|ship|close)\s*:\s*(.*)$", re.IGNORECASE
)
CONCLUIDO_RE = re.compile(r"^concluido em\s+(\d{4}-\d{2}-\d{2})\s*$", re.IGNORECASE)
# Marca de skip com motivo no corpo da nota: "skip: <motivo>", "skip - <motivo>" ou "skip (<motivo>)".
SKIP_CORPO_RE = re.compile(r"\bskip\b[ \t]*(?:[:\u2013\u2014-][ \t]*|\([ \t]*)\w", re.IGNORECASE)
# Secao da nota em que cada estagio escreve (templates das skills). O Plan escreve no resto da nota.
SECAO_DO_ESTAGIO = {"design": "Design", "build": "Execucao", "verify": "Verificacao",
                    "ship": "Entrega", "close": "Resultado"}


def normalizar(texto):
    """Minusculas e sem acento, para comparar rotulos."""
    sem = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem if not unicodedata.combining(c)).lower()


def parse_frontmatter(texto):
    """YAML minimo: chave: valor e listas (inline [a, b] ou em bloco)."""
    fm = {}
    if not texto.startswith("---"):
        return fm
    linhas = texto.splitlines()
    chave_lista = None
    for linha in linhas[1:]:
        if linha.strip() == "---":
            break
        if chave_lista and re.match(r"^\s+-\s*", linha):
            fm[chave_lista].append(linha.strip()[1:].strip().strip("'\""))
            continue
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", linha)
        if not m:
            continue
        chave, valor = m.group(1), m.group(2)
        valor = re.sub(r"\s+#.*$", "", valor).strip()
        chave_lista = None
        if valor == "":
            fm[chave] = []
            chave_lista = chave
        elif valor.startswith("[") and valor.endswith("]"):
            itens = [v.strip().strip("'\"") for v in valor[1:-1].split(",")]
            fm[chave] = [v for v in itens if v]
        else:
            fm[chave] = valor.strip("'\"")
    return fm


def secao(texto, titulo, nivel=2):
    """Texto de uma secao '## titulo' (ate o proximo titulo de nivel <= nivel)."""
    alvo = normalizar(titulo)
    linhas = texto.splitlines()
    dentro = False
    saida = []
    for linha in linhas:
        m = re.match(r"^(#{1,6})\s+(.*)$", linha)
        if m:
            n = len(m.group(1))
            if dentro and n <= nivel:
                break
            if n == nivel and normalizar(m.group(2)).strip() == alvo:
                dentro = True
                continue
        if dentro:
            saida.append(linha)
    return "\n".join(saida) if dentro else None


def dividir_skips(texto):
    """Divide 'a (x, y), b' em ['a (x, y)', 'b'], respeitando parenteses."""
    itens, atual, nivel = [], "", 0
    for c in texto:
        if c == "(":
            nivel += 1
        elif c == ")":
            nivel = max(0, nivel - 1)
        if c in ",;" and nivel == 0:
            itens.append(atual.strip())
            atual = ""
        else:
            atual += c
    if atual.strip():
        itens.append(atual.strip())
    return [i for i in itens if i]


def skip_tem_motivo(item):
    return bool(re.search(r"\(.+\)", item)) or bool(re.search(r"\s[-:]\s\S", item))


def parse_linha_registro(linha):
    """Interpreta uma linha do Registro. Tolerante: devolve None se nao for linha de estagio."""
    m = LINHA_REGISTRO_RE.match(linha)
    if not m:
        return None
    estagio = m.group(1).lower()
    resto = m.group(2)
    partes = [p.strip() for p in re.split(r"\s*·\s*", resto) if p.strip()]
    esquema = CAMPOS_REGISTRO[estagio]
    chaves = sorted(esquema["obrigatorios"] + esquema["opcionais"], key=len, reverse=True)
    reg = {"estagio": estagio, "data": None, "campos": {}, "skips": None, "problemas": []}
    for i, parte in enumerate(partes):
        pn = normalizar(parte)
        if i == 0:
            mc = CONCLUIDO_RE.match(pn)
            if mc:
                reg["data"] = mc.group(1)
                continue
            reg["problemas"].append("sem data")
        if pn.startswith("skips:") or pn.startswith("skip:"):
            reg["skips"] = parte.split(":", 1)[1].strip()
            continue
        achou = False
        for chave in chaves:
            if pn == chave or pn.startswith(chave + " "):
                valor = parte[len(chave):].strip()
                if chave in esquema["numericos"]:
                    valor = int(valor) if re.fullmatch(r"\d+", valor) else valor
                    if not isinstance(valor, int):
                        reg["problemas"].append("%s nao numerico" % chave)
                if chave == "modelo":
                    valor = normalizar(valor)
                    if valor not in MODELOS:
                        reg["problemas"].append("modelo fora da lista")
                reg["campos"][chave] = valor
                achou = True
                break
        if not achou:
            reg["problemas"].append("campo desconhecido")
    for chave in esquema["obrigatorios"]:
        if chave not in reg["campos"]:
            reg["problemas"].append("falta %s" % chave)
    if reg["skips"] is None:
        reg["problemas"].append("falta skips")
    reg["valida"] = not reg["problemas"]
    # skips
    if reg["skips"] is not None and normalizar(reg["skips"]).strip() not in ("nenhum", "nenhuma", ""):
        itens = dividir_skips(reg["skips"])
        reg["n_skips"] = len(itens)
        # "a, b, c (motivo)": o motivo entre parenteses vale para os itens anteriores sem motivo proprio.
        # Sem motivo ficam so os itens depois do ultimo item com motivo.
        sem = 0
        for item in itens:
            sem = 0 if skip_tem_motivo(item) else sem + 1
        reg["skips_sem_motivo"] = sem
    else:
        reg["n_skips"] = 0
        reg["skips_sem_motivo"] = 0
    return reg


def parse_registro(texto_nota):
    """Linhas do 'Registro de etapas'. Se um estagio aparece duas vezes, vale a ultima."""
    corpo = secao(texto_nota, "Registro de etapas")
    if corpo is None:
        return {}
    registro = {}
    for linha in corpo.splitlines():
        reg = parse_linha_registro(linha)
        if reg:
            registro[reg["estagio"]] = reg
    return registro


def skips_sem_motivo_na_nota(texto_nota, registro):
    """Skips do Registro sem motivo na linha nem no corpo da secao do estagio.

    A linha do Registro lista os passos pulados; o motivo fica na linha (entre parenteses) ou no corpo
    da secao do estagio, como "skip: <motivo>". O texto do corpo e livre e nao repete o nome do passo,
    entao a conta e por quantidade, estagio a estagio: skips sem motivo na linha menos marcas de skip
    com motivo na secao do estagio (minimo 0). O Plan nao tem secao propria: vale o resto da nota.
    Fatia de epico (`pai:`) herda o Plan da nota-mae: na linha `plan`, "ver nota-mae" e o motivo.
    """
    plan = registro.get("plan")
    if (plan and pais_da_fatia(parse_frontmatter(texto_nota))
            and re.fullmatch(r"ver (a )?nota[- ]mae", normalizar(plan.get("skips") or "").strip())):
        registro = {e: r for e, r in registro.items() if e != "plan"}
    secoes = {e: secao(texto_nota, titulo) or "" for e, titulo in SECAO_DO_ESTAGIO.items()}
    resto = texto_nota
    for s in list(secoes.values()) + [secao(texto_nota, "Registro de etapas") or ""]:
        resto = resto.replace(s, "")
    return sum(
        max(0, r["skips_sem_motivo"] - len(SKIP_CORPO_RE.findall(secoes.get(est, resto))))
        for est, r in registro.items() if r["skips_sem_motivo"]
    )


def normalizar_secao(texto):
    """Para comparar versoes: ignora marcacao de checkbox e espacos."""
    if texto is None:
        return None
    t = re.sub(r"\[[xX ]\]", "[ ]", texto)
    linhas = [re.sub(r"\s+", " ", l).strip() for l in t.splitlines()]
    return "\n".join(l for l in linhas if l)


def frase_do_modelo(linha):
    """Frase ainda igual ao modelo da spec (`Quando ..., entao ...`). Reticencias no meio do texto nao contam."""
    return re.search(r"\b(quando|entao)\s*\.\.\.", normalizar(linha)) is not None


def itens_nao_preenchidos(corpo, marcador):
    """Conta itens vazios ou com campos do modelo; permite conteudo em linhas seguintes.

    `marcador` captura o corpo depois do identificador. A conferencia e de preenchimento,
    nao de qualidade do texto. Chamado pelo conferidor, sem mudar os indicadores de metricas.
    """
    itens = []
    for linha in re.sub(r"<!--.*?-->", "", corpo or "", flags=re.S).splitlines():
        m = marcador.match(linha)
        if m:
            itens.append(m.group(1) or "")
        elif itens:
            itens[-1] += "\n" + linha
    return sum(
        not item.strip(" \t\r\n.*_`…-")
        or bool(re.search(r"<(?:o que muda|modulo|teste|regra|contrato)>", normalizar(item)))
        for item in itens
    )


def checar_dod(texto_nota):
    """Quantas das 5 categorias da Definicao de pronto estao preenchidas."""
    corpo = secao(texto_nota, "Definicao de pronto")
    if corpo is None:
        return 0
    blocos = {}
    atual = None
    for linha in corpo.splitlines():
        ln = normalizar(linha)
        m = re.match(r"^\s*[-*]\s*\*\*([^*:]+):?\*\*:?(.*)$", ln)
        if m and m.group(1).strip() in CATEGORIAS_DOD:
            atual = m.group(1).strip()
            blocos[atual] = [m.group(2)]
            continue
        if atual:
            blocos[atual].append(ln)
    ok = 0
    for cat in CATEGORIAS_DOD:
        linhas = blocos.get(cat, [])
        texto = "\n".join(linhas)
        if re.search(r"nao se aplica\s*-\s*\S", texto):
            ok += 1
        elif any(re.search(r"\[[x ]\]\s*\S", l) and not frase_do_modelo(l) for l in linhas):
            ok += 1
    return ok


def pais_da_fatia(fm):
    """Valores de `pai:` do frontmatter. Lista vazia = a nota nao e fatia de epico."""
    pai = fm.get("pai")
    return [p for p in (pai if isinstance(pai, list) else [pai]) if isinstance(p, str) and p.strip()]


def linka_a_mae(corpo, pais):
    alvos_pai = {normalizar(l.strip()) for p in pais for l in LINK_RE.findall(p)}
    return any(normalizar(l.strip()) in alvos_pai for l in LINK_RE.findall(corpo))


def checar_prova(texto_nota, fm=None):
    """"propria" (a secao tem a prova ou o motivo de nao ter), "herdada" (fatia de epico, com `pai:` no
    frontmatter, cuja secao aponta para a nota-mae por texto ou por link) ou "" (sem prova)."""
    corpo = secao(texto_nota, "Prova com dado real", nivel=3)
    if corpo is None:
        return ""
    t = normalizar(corpo).strip()
    if not t or t.startswith("<"):
        return ""
    if re.search(r"fonte|nao se aplica\s*-\s*\S|prova indisponivel\s*-\s*\S", t):
        return "propria"
    pais = pais_da_fatia(fm if fm is not None else parse_frontmatter(texto_nota))
    if pais and (re.search(r"\bmae\b", t) or linka_a_mae(corpo, pais)):
        return "herdada"
    return ""


def checar_contrato(texto_nota, fm=None):
    """Contrato valido: tem C1; ou, em fatia de epico (pai: no frontmatter),
    cita um C<n> ou faz link para a nota-mae."""
    corpo = secao(texto_nota, "Contrato")
    if not corpo:
        return False
    if re.search(r"\bC1\b", corpo):
        return True
    pais = pais_da_fatia(fm if fm is not None else parse_frontmatter(texto_nota))
    if not pais:
        return False
    if re.search(r"\bC\d+\b", corpo):
        return True
    return linka_a_mae(corpo, pais)
