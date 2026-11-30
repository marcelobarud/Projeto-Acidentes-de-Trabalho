"""Ingere, trata e valida os lotes públicos da CAT por competência nominal."""

import argparse
import csv
import json
from pathlib import Path
import sys
from time import perf_counter

from cat.pipeline import Area, executar


RAIZ = Path(__file__).resolve().parents[1]
PILOTO = ("2026-08", "2026-09")


def argumento_local(valor):
    competencia, separador, caminho = valor.partition("=")
    if not separador or not caminho:
        raise argparse.ArgumentTypeError("Use AAAA-MM=caminho-do-zip.")
    return competencia, Path(caminho)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="acao", required=True)
    for acao, ajuda in (("ingerir", "Coleta ou confere os ZIPs no cache local."),
                        ("processar", "Publica uma janela usando o cache local."),
                        ("executar", "Coleta, processa e valida uma janela."),
                        ("validar", "Valida o manifesto ativo e os arquivos que ele referencia.")):
        comando = comandos.add_parser(acao, help=ajuda)
        if acao == "validar":
            continue
        comando.add_argument("--competencia", action="append", metavar="AAAA-MM",
                             help="Repita para cada mês da janela. Padrão: 2026-08 e 2026-09.")
        if acao != "processar":
            origem = comando.add_mutually_exclusive_group()
            origem.add_argument("--local", action="append", type=argumento_local, metavar="AAAA-MM=ZIP",
                                help="Importa um ZIP oficial com SHA-256 registrado no inventário.")
            origem.add_argument("--atualizar", action="store_true", help="Consulta novamente a URL oficial.")
        if acao != "ingerir":
            comando.add_argument("--reprocessar", action="store_true", help="Executa novamente a transformação.")
    args = parser.parse_args()
    locais = getattr(args, "local", None) or []
    competencias = getattr(args, "competencia", None) or PILOTO
    if len(dict(locais)) != len(locais) or set(dict(locais)) - set(competencias):
        parser.error("Forneça no máximo um ZIP local para cada competência selecionada.")
    area = Area(RAIZ / "data")
    inicio = perf_counter()
    try:
        status, manifesto, totais = executar(
            area, RAIZ / "docs/dados/inventario-cat.json", RAIZ / "docs/dados/amostras-cat.json", competencias,
            acao=args.acao, locais=dict(locais), atualizar=getattr(args, "atualizar", False),
            forcar=getattr(args, "reprocessar", False),
        )
    except (ValueError, OSError, KeyError, csv.Error) as erro:
        print(f"Execução bloqueada: {erro}", file=sys.stderr)
        return 1
    saida = {"status": status, "segundos": round(perf_counter() - inicio, 3), **totais}
    if manifesto:
        saida.update(manifesto=str(area.manifesto), diretorio_csv=str(area.dados / manifesto["diretorio_csv"]),
                     status_referencia=manifesto["status_referencia"])
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
