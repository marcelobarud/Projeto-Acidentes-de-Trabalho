"""Armazena localmente e verifica referências oficiais CBO e CNAE.

Os arquivos-fonte não são copiados para o repositório. O diretório de cache é
obrigatório; use o diretório persistente ignorado ou outro fora do projeto. Cada registro cria arquivos
imutáveis por hash e um manifesto sem caminho da origem fornecida pelo usuário.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

if __package__:
    from .cbo_enriquecimento import carregar_referencia
    from .cnae_referencia import ler_classes
else:
    from cbo_enriquecimento import carregar_referencia
    from cnae_referencia import ler_classes


URL_CBO = "https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads"
URL_CNAE = "https://servicodados.ibge.gov.br/api/v2/cnae/classes"
RAIZ_PROJETO = Path(__file__).resolve().parents[2]
CACHE_PERSISTENTE_IGNORADO = RAIZ_PROJETO / "data" / "referencias-oficiais"


class ErroReferenciaLocal(ValueError):
    """Fonte inválida, cache inseguro ou manifesto inconsistente."""


def sha256_bytes(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def sha256_arquivo(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def hash_canonico(dados: object) -> str:
    serializado = json.dumps(
        dados, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return sha256_bytes(serializado)


def _fora_do_projeto(caminho: Path) -> bool:
    try:
        caminho.resolve().relative_to(RAIZ_PROJETO)
    except ValueError:
        return True
    return caminho.resolve() != CACHE_PERSISTENTE_IGNORADO.resolve()


def _validar_cache(caminho: Path) -> Path:
    destino = caminho.expanduser().resolve()
    if not _fora_do_projeto(destino):
        ignorado = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", str(destino)],
            cwd=RAIZ_PROJETO, check=False,
        )
        if ignorado.returncode != 0:
            raise ErroReferenciaLocal("O cache dentro do projeto precisa estar ignorado pelo Git.")
    elif destino.is_relative_to(RAIZ_PROJETO):
        raise ErroReferenciaLocal(
            "Dentro do projeto, use somente data/referencias-oficiais (ignorado pelo Git)."
        )
    if destino == Path(destino.anchor):
        raise ErroReferenciaLocal("A raiz do volume não pode ser usada como armazenamento.")
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def _copiar_por_hash(origem: Path, pasta: Path, extensao: str) -> tuple[Path, str, int]:
    arquivo_origem = origem.expanduser().resolve(strict=True)
    if not arquivo_origem.is_file():
        raise ErroReferenciaLocal("A referência de origem não é um arquivo regular.")
    digest = sha256_arquivo(arquivo_origem)
    destino = pasta / f"{digest}{extensao}"
    pasta.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        if sha256_arquivo(destino) != digest:
            raise ErroReferenciaLocal("Cache existente não corresponde ao hash do nome.")
    else:
        temporario: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(dir=pasta, prefix=".entrada-", delete=False) as tmp:
                temporario = Path(tmp.name)
                with arquivo_origem.open("rb") as fonte:
                    shutil.copyfileobj(fonte, tmp)
            if sha256_arquivo(temporario) != digest:
                raise ErroReferenciaLocal("A cópia local não preservou o hash da origem.")
            os.replace(temporario, destino)
        finally:
            if temporario and temporario.exists():
                temporario.unlink()
    return destino, digest, arquivo_origem.stat().st_size


def _validar_cbo(caminho: Path) -> dict:
    tabelas, contagens = carregar_referencia(caminho)
    with zipfile.ZipFile(caminho) as pacote:
        membros = []
        for nome in sorted(n for n in pacote.namelist() if n.lower().endswith(".csv")):
            conteudo = pacote.read(nome)
            membros.append({"nome": nome, "bytes": len(conteudo), "sha256": sha256_bytes(conteudo)})
    canonico = {
        tabela: [[codigo, titulo] for codigo, titulo in sorted(linhas.items())]
        for tabela, linhas in sorted(tabelas.items())
    }
    return {
        "edicao_declarada": "CBO2002 (o pacote não identifica revisão/vigência aplicável à CAT)",
        "validacao": "aprovada",
        "contagens_hierarquia": contagens,
        "membros_csv": membros,
        "derivado_canonico_sha256": hash_canonico(canonico),
        "redistribuicao": "não autorizada pelo processo; termos específicos não confirmados",
    }


def _validar_cnae(caminho: Path) -> dict:
    classes = ler_classes(caminho)
    canonico = {codigo: classes[codigo] for codigo in sorted(classes)}
    return {
        "edicao_declarada": "CNAE 2.0, nível de classe; vigência cadastral do campo CAT não inferida",
        "validacao": "aprovada",
        "quantidade_classes": len(classes),
        "prefixos_4_digitos_univocos": True,
        "derivado_canonico_sha256": hash_canonico(canonico),
        "redistribuicao": "termos a confirmar na fonte; cópia mantida somente no cache local",
    }


def registrar(cache: Path, cbo_zip: Path | None, cnae_json: Path | None) -> Path:
    if cbo_zip is None and cnae_json is None:
        raise ErroReferenciaLocal("Informe --cbo-zip e/ou --cnae-json.")
    cache = _validar_cache(cache)
    referencias: dict[str, dict] = {}
    for chave, origem, subpasta, extensao, url, validar in (
        ("cbo", cbo_zip, "cbo", ".zip", URL_CBO, _validar_cbo),
        ("cnae", cnae_json, "cnae", ".json", URL_CNAE, _validar_cnae),
    ):
        if origem is None:
            continue
        destino, digest, tamanho = _copiar_por_hash(origem, cache / subpasta, extensao)
        detalhe = validar(destino)
        referencias[chave] = {
            "fonte": url,
            "coletado_em_utc": None,
            "registrado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sha256_bruto": digest,
            "bytes_brutos": tamanho,
            "arquivo_local": str(destino.relative_to(cache)),
            "detalhes": detalhe,
        }
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    manifesto = cache / f"manifesto-{carimbo}.json"
    conteudo = {
        "formato_manifesto": 1,
        "aviso": "Referências locais de origem oficial; não redistribuir os brutos sem validar os termos.",
        "referencias": referencias,
    }
    manifesto.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifesto


def verificar(cache: Path) -> dict:
    cache = _validar_cache(cache)
    manifestos = sorted(cache.glob("manifesto-*.json"))
    if not manifestos:
        raise ErroReferenciaLocal("Nenhum manifesto local encontrado.")
    resumo = {"manifestos": len(manifestos), "referencias": 0, "aprovadas": 0}
    for manifesto in manifestos:
        try:
            dados = json.loads(manifesto.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as erro:
            raise ErroReferenciaLocal(f"Manifesto inválido: {manifesto.name}") from erro
        for chave, item in dados.get("referencias", {}).items():
            resumo["referencias"] += 1
            relativo = Path(item.get("arquivo_local", ""))
            if relativo.is_absolute() or ".." in relativo.parts or chave not in {"cbo", "cnae"}:
                raise ErroReferenciaLocal(f"Referência inválida em {manifesto.name}.")
            arquivo = (cache / relativo).resolve(strict=True)
            try:
                arquivo.relative_to(cache.resolve())
            except ValueError as erro:
                raise ErroReferenciaLocal("O manifesto aponta para fora do cache local.") from erro
            if not arquivo.is_file() or sha256_arquivo(arquivo) != item.get("sha256_bruto"):
                raise ErroReferenciaLocal(f"Hash bruto divergente em {manifesto.name}.")
            detalhe = _validar_cbo(arquivo) if chave == "cbo" else _validar_cnae(arquivo)
            if detalhe["derivado_canonico_sha256"] != item["detalhes"].get("derivado_canonico_sha256"):
                raise ErroReferenciaLocal(f"Hash derivado divergente em {manifesto.name}.")
            resumo["aprovadas"] += 1
    return resumo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--armazenamento-local", type=Path, required=True, help="Diretório persistente ignorado ou fora do repositório")
    parser.add_argument("--cbo-zip", type=Path, help="ZIP oficial CBO já obtido da fonte MTE")
    parser.add_argument("--cnae-json", type=Path, help="JSON oficial da API CNAE/IBGE já obtido")
    parser.add_argument("--verificar", action="store_true", help="Revalida hashes brutos e derivados no cache")
    args = parser.parse_args(argv)
    try:
        resultado = verificar(args.armazenamento_local) if args.verificar else {
            "manifesto": str(registrar(args.armazenamento_local, args.cbo_zip, args.cnae_json))
        }
    except (ErroReferenciaLocal, ValueError, OSError, zipfile.BadZipFile) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
