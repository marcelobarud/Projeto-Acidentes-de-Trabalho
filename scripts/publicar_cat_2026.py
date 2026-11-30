"""Publica localmente os campos analíticos aprovados do cenário B CAT 2026."""

import json
from pathlib import Path
import sys
import csv

from cat.publicacao_analitica import publicar, validar_publicacao


RAIZ = Path(__file__).resolve().parents[1]


def main():
    try:
        manifesto = publicar(RAIZ)
        validacao = validar_publicacao(RAIZ, manifesto)
    except (OSError, ValueError, KeyError, csv.Error) as erro:
        print(f"Publicação analítica bloqueada: {erro}", file=sys.stderr)
        return 1
    print(json.dumps({"manifesto": "data/analitica/cat/manifesto.json", **validacao}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
