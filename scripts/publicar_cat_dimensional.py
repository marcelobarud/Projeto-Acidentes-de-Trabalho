"""Publica e informa o snapshot dimensional ativo a configurar no Power BI."""

import csv
import json
from pathlib import Path
import sys
from time import perf_counter

from cat.publicacao_dimensional import publicar


def main():
    inicio = perf_counter()
    try:
        pasta, manifesto = publicar(Path(__file__).resolve().parents[1])
    except (OSError, ValueError, KeyError, csv.Error) as erro:
        print(f"Publicação dimensional bloqueada: {erro}", file=sys.stderr)
        return 1
    print(json.dumps({
        "snapshot_ativo": str(pasta),
        "registros": manifesto["registros"],
        "tabelas": len(manifesto["tabelas"]),
        "segundos": round(perf_counter() - inicio, 3),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
