#!/usr/bin/env python3
"""Espera os checks do PR aparecerem antes de acompanhar o CI.

Uso:
    python task-comum/esperar_checks.py <pr> [--maximo 600] [--intervalo 15]

Logo depois do push, o GitHub leva de segundos a minutos para registrar os checks, e nesse tempo
`gh pr checks` responde "no checks reported". Em projeto com CI isso nao e verde: o script consulta
de novo ate aparecer um check ou acabar o prazo.

Saida (codigo):
    0  apareceram checks: siga com `gh pr checks <pr> --watch`
    2  o gh falhou por outro motivo (autenticacao, PR inexistente): a mensagem dele vai junto
    3  nenhum check no prazo
Somente biblioteca padrao; precisa do `gh` autenticado.
"""

import argparse
import json
import subprocess
import sys
import time

SEM_CHECKS = "no checks reported"


def consultar(pr, gh):
    """("checks", n) | ("sem checks", 0) | ("erro", mensagem)."""
    r = subprocess.run(gh + ["pr", "checks", str(pr), "--json", "name,state,bucket"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    texto = (r.stdout or "") + (r.stderr or "")
    if SEM_CHECKS in texto:
        return "sem checks", 0
    # codigos do gh pr checks: 0 verde, 1 algum falhou (ou erro do proprio gh), 8 pendente
    try:
        checks = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        checks = None
    if r.returncode in (0, 1, 8) and isinstance(checks, list) and checks:
        return "checks", len(checks)
    if r.returncode == 0 and checks == []:
        return "sem checks", 0
    return "erro", texto.strip() or "gh saiu com codigo %d" % r.returncode


def esperar(pr, maximo=600, intervalo=15, gh=("gh",), agora=time.monotonic, dormir=time.sleep):
    inicio = agora()
    while True:
        estado, valor = consultar(pr, list(gh))
        if estado == "checks":
            print("esperar_checks: %d checks registrados" % valor)
            return 0
        if estado == "erro":
            print(valor)
            print("esperar_checks: erro do gh")
            return 2
        if agora() - inicio >= maximo:
            print("esperar_checks: nenhum check em %d s" % maximo)
            return 3
        dormir(intervalo)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Espera os checks do PR aparecerem.")
    parser.add_argument("pr")
    parser.add_argument("--maximo", type=int, default=600, help="segundos (padrao 600)")
    parser.add_argument("--intervalo", type=int, default=15, help="segundos entre consultas (padrao 15)")
    args = parser.parse_args(argv)
    return esperar(args.pr, args.maximo, args.intervalo)


if __name__ == "__main__":
    sys.exit(main())
