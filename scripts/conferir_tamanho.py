#!/usr/bin/env python3
"""Confere se algum texto das skills passou do limite de tamanho.

Uso:
    python scripts/conferir_tamanho.py [raiz do repositorio]

Conta os arquivos `.md` das pastas `task-*` (SKILL.md, regras, referencias, templates, tipos),
fora de pastas de teste. Codigo, testes, licencas, o README.md e os scripts nao contam.
Arquivo acima do limite: divida ou corte (ver CONTRIBUTING.md). Somente biblioteca padrao.

Saida: uma linha por arquivo acima do limite e a linha final `conferir_tamanho: ok` ou
`conferir_tamanho: <N> arquivos acima de <limite> bytes`. Codigo de saida: 0 ok, 1 acima do limite.
"""

import os
import sys

LIMITE_BYTES = 20 * 1024
PASTAS_FORA = {"tests", "test", "__pycache__"}


def textos_das_skills(raiz):
    for pasta in sorted(os.listdir(raiz)):
        if not (pasta.startswith("task-") and os.path.isdir(os.path.join(raiz, pasta))):
            continue
        for atual, dirs, arquivos in os.walk(os.path.join(raiz, pasta)):
            dirs[:] = sorted(d for d in dirs if d not in PASTAS_FORA)
            for nome in sorted(arquivos):
                if nome.endswith(".md"):
                    yield os.path.join(atual, nome)


def acima_do_limite(raiz, limite=LIMITE_BYTES):
    """Lista de (caminho relativo com /, tamanho em bytes) acima do limite."""
    grandes = []
    for caminho in textos_das_skills(raiz):
        tamanho = os.path.getsize(caminho)
        if tamanho > limite:
            grandes.append((os.path.relpath(caminho, raiz).replace("\\", "/"), tamanho))
    return grandes


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    raiz = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    grandes = acima_do_limite(raiz)
    for rel, tamanho in grandes:
        print("%s: %d bytes" % (rel, tamanho))
    if grandes:
        print("conferir_tamanho: %d arquivos acima de %d bytes" % (len(grandes), LIMITE_BYTES))
        return 1
    print("conferir_tamanho: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
