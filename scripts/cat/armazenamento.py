"""Auditoria local e simulação estritamente somente leitura do armazenamento CAT."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
import json
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True


class AuditoriaSeguraError(RuntimeError):
    """A auditoria não pode continuar sem violar uma condição de segurança."""


def _dentro(caminho: Path, raiz: Path) -> bool:
    try:
        caminho.relative_to(raiz)
        return True
    except ValueError:
        return False


def _reparse(stat_result) -> bool:
    # FILE_ATTRIBUTE_REPARSE_POINT: symlink, junction e outros pontos de reanálise.
    return bool(getattr(stat_result, "st_file_attributes", 0) & 0x400)


def _inventariar(raiz: Path) -> tuple[dict[str, dict], list[str]]:
    """Retorna snapshot por caminho relativo sem seguir links/reparse points."""
    snapshot: dict[str, dict] = {}
    problemas: list[str] = []
    for pasta, diretorios, arquivos in os.walk(raiz, topdown=True, followlinks=False):
        base = Path(pasta)
        mantidos = []
        for nome in diretorios:
            caminho = base / nome
            rel = caminho.relative_to(raiz).as_posix()
            try:
                info = caminho.lstat()
            except OSError:
                problemas.append(rel)
                continue
            if caminho.is_symlink() or _reparse(info):
                problemas.append(rel)
                snapshot[rel] = {"tipo": "link_ou_reparse", "bytes": 0,
                                 "mtime_ns": info.st_mtime_ns, "inode": info.st_ino}
                continue
            if not _dentro(caminho.resolve(), raiz):
                problemas.append(rel)
                continue
            mantidos.append(nome)
            snapshot[rel] = {"tipo": "diretorio", "bytes": 0,
                             "mtime_ns": info.st_mtime_ns, "inode": info.st_ino}
        diretorios[:] = mantidos
        for nome in arquivos:
            caminho = base / nome
            rel = caminho.relative_to(raiz).as_posix()
            try:
                info = caminho.lstat()
            except OSError:
                problemas.append(rel)
                continue
            if caminho.is_symlink() or _reparse(info):
                problemas.append(rel)
                snapshot[rel] = {"tipo": "link_ou_reparse", "bytes": 0,
                                 "mtime_ns": info.st_mtime_ns, "inode": info.st_ino}
                continue
            if not _dentro(caminho.resolve(), raiz) or not caminho.is_file():
                problemas.append(rel)
                continue
            snapshot[rel] = {"tipo": "arquivo", "bytes": info.st_size,
                             "mtime_ns": info.st_mtime_ns, "inode": info.st_ino}
    return snapshot, problemas


def _git_rastreados(raiz: Path) -> set[str]:
    resultado = subprocess.run(
        ["git", "-C", str(raiz), "ls-files", "-z"],
        check=True, capture_output=True,
    )
    return {item.decode("utf-8", "surrogateescape").replace("\\", "/")
            for item in resultado.stdout.split(b"\0") if item}


class _BloqueioPipeline:
    """Usa o lock existente do pipeline sem criá-lo ou alterar seu conteúdo."""

    def __init__(self, caminho: Path):
        self.caminho = caminho
        self.arquivo = None
        self.locked = False

    def __enter__(self):
        try:
            antes = self.caminho.lstat()
        except OSError as exc:
            raise AuditoriaSeguraError("Lock persistente do pipeline ilegível.") from exc
        if self.caminho.is_symlink() or _reparse(antes) or not self.caminho.is_file():
            raise AuditoriaSeguraError("Lock do pipeline não é um arquivo regular local.")
        if os.path.normcase(str(self.caminho.resolve(strict=True))) != os.path.normcase(str(self.caminho)):
            raise AuditoriaSeguraError("Lock do pipeline resolve para outro caminho.")
        self.arquivo = self.caminho.open("r+b")
        try:
            depois = os.fstat(self.arquivo.fileno())
            if (antes.st_dev, antes.st_ino) != (depois.st_dev, depois.st_ino):
                raise AuditoriaSeguraError("Lock do pipeline mudou durante a abertura.")
            if os.name == "nt":
                import msvcrt
                self.arquivo.seek(0)
                msvcrt.locking(self.arquivo.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.arquivo.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except AuditoriaSeguraError:
            self.arquivo.close()
            self.arquivo = None
            raise
        except (OSError, BlockingIOError) as exc:
            self.arquivo.close()
            self.arquivo = None
            raise AuditoriaSeguraError("Pipeline CAT em execução; repita a auditoria depois.") from exc
        self.locked = True
        return self

    def __exit__(self, exc_type, exc, traceback):
        if self.arquivo:
            try:
                if self.locked:
                    if os.name == "nt":
                        import msvcrt
                        self.arquivo.seek(0)
                        msvcrt.locking(self.arquivo.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(self.arquivo.fileno(), fcntl.LOCK_UN)
            finally:
                self.arquivo.close()


def _ler_json(caminho: Path):
    with caminho.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def _manifesto_incremental_referenciado(data: Path, manifesto_ativo: dict, snapshot: dict) -> dict:
    """Valida o manifesto temporário da expansão, sem listar a árvore TEMP."""
    raiz_auditora = Path(__file__).resolve().parents[2]
    if os.path.normcase(str(data.parent.resolve())) != os.path.normcase(str(raiz_auditora)):
        return {"status": "não consultado para projeto externo", "caminho_relativo": None}
    pasta_temp = Path(tempfile.gettempdir()).absolute()
    pasta_relacionada = pasta_temp / "cat-fase-231-medicoes"
    try:
        info_pasta = pasta_relacionada.lstat()
    except FileNotFoundError:
        return {"status": "não localizado", "caminho_relativo": "$TEMP/cat-fase-231-medicoes/incremental-manifesto.json"}
    if (pasta_relacionada.is_symlink() or _reparse(info_pasta) or not pasta_relacionada.is_dir()
            or os.path.normcase(str(pasta_relacionada.resolve(strict=True))) != os.path.normcase(str(pasta_relacionada))):
        raise AuditoriaSeguraError("Pasta temporária CAT relacionada não é diretório físico local.")
    caminho = pasta_relacionada / "incremental-manifesto.json"
    if not caminho.exists():
        return {"status": "não localizado", "caminho_relativo": "$TEMP/cat-fase-231-medicoes/incremental-manifesto.json"}
    info = caminho.lstat()
    if caminho.is_symlink() or _reparse(info) or not caminho.is_file():
        raise AuditoriaSeguraError("Manifesto incremental externo não é arquivo regular.")
    if (caminho.resolve(strict=True).parent != pasta_relacionada.resolve(strict=True)
            or os.path.normcase(str(caminho.resolve(strict=True))) != os.path.normcase(str(caminho))):
        raise AuditoriaSeguraError("Manifesto incremental externo aponta para fora da pasta CAT relacionada.")
    before = (info.st_size, info.st_mtime_ns, info.st_ino)
    try:
        from .pipeline import Area, validar
    except ImportError:  # execução direta pelo caminho scripts/cat/armazenamento.py
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        from scripts.cat.pipeline import Area, validar
    with caminho.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        if (before[0], before[2]) != (opened.st_size, opened.st_ino):
            raise AuditoriaSeguraError("Manifesto incremental externo mudou durante a abertura.")
        anterior = json.loads(stream.read().decode("utf-8"))
    dir_relativo = Path(anterior["diretorio_csv"])
    if dir_relativo.is_absolute() or ".." in dir_relativo.parts:
        raise AuditoriaSeguraError("Manifesto incremental referencia publicação fora do projeto.")
    pasta_lexica = data / dir_relativo
    pasta = pasta_lexica.resolve(strict=False)
    raiz_tratados = (data / "tratados/cat").resolve(strict=True)
    if (pasta.parent != raiz_tratados or not _dentro(pasta, raiz_tratados)
            or os.path.normcase(str(pasta)) != os.path.normcase(str(pasta_lexica))):
        raise AuditoriaSeguraError("Manifesto incremental referencia publicação fora de tratados/cat.")
    id_anterior = pasta.name
    if id_anterior == Path(manifesto_ativo["diretorio_csv"]).name:
        raise AuditoriaSeguraError("Manifesto incremental temporário não representa publicação anterior.")
    try:
        if not pasta.is_dir():
            raise ValueError("Publicação incremental não está presente na árvore CAT.")
        totais = validar(Area(data), anterior)
    except (OSError, ValueError, KeyError, json.JSONDecodeError):
        status = "inválido ou divergente segundo scripts.cat.pipeline.validar"
        totais = None
    else:
        status = "válido segundo scripts.cat.pipeline.validar"
    after = caminho.stat()
    if before != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise AuditoriaSeguraError("Manifesto incremental externo mudou durante a validação.")
    bytes_publicacao = sum(item["bytes"] for relative, item in snapshot.items()
                           if item["tipo"] == "arquivo" and _dentro(data / Path(relative), pasta))
    return {"status": status, "caminho_relativo": "$TEMP/cat-fase-231-medicoes/incremental-manifesto.json",
            "bytes_manifesto": before[0], "id_publicacao": id_anterior,
            "bytes_publicacao": bytes_publicacao, "totais_reconciliados": totais}


def auditar(raiz_projeto: str | Path, *, agora: datetime | None = None,
            limite_temporario_horas: int = 24) -> dict:
    """Audita caminhos CAT reconhecidos e somente reporta candidatos hipotéticos.

    Esta função não oferece modo de exclusão nem grava relatório. O lock existente
    do pipeline é mantido durante o snapshot; alterações externas são detectadas
    por dois inventários consecutivos.
    """
    raiz_solicitada = Path(raiz_projeto).absolute()
    raiz = raiz_solicitada.resolve(strict=True)
    if os.path.normcase(str(raiz_solicitada)) != os.path.normcase(str(raiz)):
        raise AuditoriaSeguraError("A raiz do projeto não pode ser symlink, junction ou caminho redirecionado.")
    if not (raiz / ".git").exists():
        raise AuditoriaSeguraError("A raiz informada não contém metadados Git locais.")
    data = (raiz / "data").resolve(strict=True)
    if not _dentro(data, raiz) or data != raiz / "data":
        raise AuditoriaSeguraError("O diretório data precisa ser físico e estar na raiz do projeto.")
    caminhos = {
        "brutos": data / "brutos/cat",
        "tratados": data / "tratados/cat",
        "cache": data / "temporarios/cat",
        "qualidade": data / "qualidade/cat",
    }
    for nome, caminho in caminhos.items():
        if caminho.exists() and (not _dentro(caminho.resolve(strict=True), data)
                                 or caminho.resolve() != caminho):
            raise AuditoriaSeguraError(f"Área {nome} aponta para fora do diretório data.")
    manifesto_path = caminhos["qualidade"] / "manifesto.json"
    if not manifesto_path.is_file():
        raise AuditoriaSeguraError("Manifesto CAT ativo ausente; não há base segura para simular retenção.")
    lock_path = caminhos["qualidade"] / "pipeline.lock"
    if not lock_path.is_file():
        raise AuditoriaSeguraError("Lock persistente do pipeline ausente; não é possível excluir concorrência com segurança.")

    agora = agora or datetime.now(timezone.utc)
    if agora.tzinfo is None:
        raise ValueError("agora deve incluir fuso horário.")
    limite = agora.timestamp() - limite_temporario_horas * 3600

    lock = _BloqueioPipeline(lock_path)
    with lock:
        primeira, links1 = _inventariar(data)
        if links1:
            raise AuditoriaSeguraError("Links simbólicos, junctions/reparse points ou caminhos ilegíveis detectados em data.")

        manifesto = _ler_json(manifesto_path)
        nome_diretorio = Path(manifesto["diretorio_csv"])
        if nome_diretorio.is_absolute() or ".." in nome_diretorio.parts:
            raise AuditoriaSeguraError("Publicação ativa do manifesto está fora de tratados/cat.")
        diretorio_lexico = data / nome_diretorio
        if diretorio_lexico.parent != caminhos["tratados"]:
            raise AuditoriaSeguraError("Publicação ativa do manifesto está fora de tratados/cat.")
        diretorio_ativo = diretorio_lexico.resolve(strict=True)
        if diretorio_ativo.parent != caminhos["tratados"]:
            raise AuditoriaSeguraError("A publicação ativa aponta para fora de tratados/cat.")
        rel_ativo = diretorio_ativo.relative_to(raiz).as_posix()
        saidas_esperadas = []
        for entrada in manifesto["recursos"]:
            if entrada.get("status") != "processado":
                continue
            nome_saida = Path(entrada["saida"]["caminho"])
            caminho_saida = data / nome_saida
            if (nome_saida.is_absolute() or ".." in nome_saida.parts or caminho_saida.parent != diretorio_ativo
                    or caminho_saida.resolve(strict=True).parent != diretorio_ativo):
                raise AuditoriaSeguraError("O manifesto aponta CSV ativo para fora da publicação informada.")
            saidas_esperadas.append(caminho_saida)
        ativos_esperados = {path.name for path in saidas_esperadas}
        ativos_reais = {p.name for p in diretorio_ativo.iterdir()}
        if not ativos_esperados or len(ativos_esperados) != len(saidas_esperadas) or ativos_esperados != ativos_reais:
            raise AuditoriaSeguraError("Composição da publicação ativa diverge do manifesto.")

        rastreados = {os.path.normcase(path) for path in _git_rastreados(raiz)}

        def rastreado(path: str) -> bool:
            return os.path.normcase(path.replace("/", os.sep)) in rastreados
        dados_por_cat: dict[str, dict] = {}
        nomes = {
            "brutos": caminhos["brutos"], "tratados": caminhos["tratados"],
            "cache": caminhos["cache"], "qualidade": caminhos["qualidade"],
        }
        for cat, base in nomes.items():
            arquivos = []
            if base.exists():
                for path, item in primeira.items():
                    abs_path = data / Path(path)
                    if item["tipo"] == "arquivo" and _dentro(abs_path, base.resolve()):
                        arquivos.append((abs_path, item))
            dados_por_cat[cat] = {
                "arquivos": len(arquivos), "bytes_logicos": sum(info["bytes"] for _, info in arquivos),
                "rastreados_git": sum(rastreado(path.relative_to(raiz).as_posix()) for path, _ in arquivos),
            }
        qualidade_subtipos = defaultdict(list)
        for path, item in primeira.items():
            full = data / Path(path)
            if item["tipo"] != "arquivo" or not _dentro(full, caminhos["qualidade"]):
                continue
            if full.name == "manifesto.json":
                chave = "manifestos"
            elif full.name.startswith("qualidade-") and full.suffix == ".json":
                chave = "relatorios_qualidade"
            elif full.name.endswith(".lock"):
                chave = "locks"
            elif full.name.startswith("auditoria"):
                chave = "auditorias"
            else:
                chave = "outros_qualidade"
            qualidade_subtipos[chave].append(item["bytes"])
        for chave, tamanhos in qualidade_subtipos.items():
            dados_por_cat[chave] = {"arquivos": len(tamanhos), "bytes_logicos": sum(tamanhos)}

        tratados_files = [(data / Path(path), item) for path, item in primeira.items()
                          if item["tipo"] == "arquivo" and _dentro(data / Path(path), caminhos["tratados"])]
        ativos = [(p, i) for p, i in tratados_files if _dentro(p, diretorio_ativo)]
        anteriores = [(p, i) for p, i in tratados_files if not _dentro(p, diretorio_ativo)]
        qualidade_files = list(caminhos["qualidade"].glob("qualidade-*.json"))
        report_ids = {p.stem.removeprefix("qualidade-") for p in qualidade_files}
        current_id = diretorio_ativo.name
        anteriores_ids = sorted({p.parent.name for p, _ in anteriores})
        comprovacao_anterior = []
        manifesto_incremental = _manifesto_incremental_referenciado(data, manifesto, primeira)
        for identificador in anteriores_ids:
            report = caminhos["qualidade"] / f"qualidade-{identificador}.json"
            if (manifesto_incremental.get("id_publicacao") == identificador
                    and manifesto_incremental.get("status", "").startswith("válido")):
                comprovacao_anterior.append({"id": identificador, "relatorio_presente": report.exists(),
                                             "manifesto_independente": False,
                                             "manifesto_incremental_externo_validado": True,
                                             "preservar_como_anterior": True,
                                             "status": "válido: manifesto incremental externo reconciliou hashes e contagens"})
            elif report.exists() and identificador in report_ids:
                comprovacao_anterior.append({"id": identificador, "relatorio_presente": True,
                                             "manifesto_independente": False,
                                             "preservar_como_anterior": False,
                                             "status": "não validável: relatório agregado não guarda hashes dos CSVs"})
            else:
                comprovacao_anterior.append({"id": identificador, "relatorio_presente": False,
                                             "manifesto_independente": False,
                                             "preservar_como_anterior": False,
                                             "status": "não validável: manifesto e relatório próprios ausentes"})

        candidatos = []
        hashes_tratados = defaultdict(list)
        hash_por_caminho = {}
        for path, item in tratados_files:
            if path.suffix.lower() == ".csv":
                with path.open("rb") as stream:
                    sha = hashlib.file_digest(stream, "sha256").hexdigest()
                hash_por_caminho[path] = sha
                hashes_tratados[sha].append(item["bytes"])

        nomes_ativos = {path.name: hash_por_caminho[path] for path in saidas_esperadas}
        for entrada in manifesto["recursos"]:
            if entrada.get("status") == "processado":
                saida = entrada["saida"]
                if nomes_ativos.get(Path(saida["caminho"]).name) != saida["sha256"]:
                    raise AuditoriaSeguraError("SHA-256 do tratado ativo diverge do manifesto.")

        anterior_validada = manifesto_incremental.get("status", "").startswith("válido")
        for evidencia in comprovacao_anterior:
            identificador = evidencia["id"]
            if (not anterior_validada or evidencia["preservar_como_anterior"] or not evidencia["relatorio_presente"]
                    or not re.fullmatch(r"[0-9a-f]{32}", identificador)):
                continue
            pasta = caminhos["tratados"] / identificador
            arquivos = list(pasta.iterdir()) if pasta.is_dir() else []
            if not arquivos or any(
                path not in hash_por_caminho or nomes_ativos.get(path.name) != hash_por_caminho[path]
                or rastreado(path.relative_to(raiz).as_posix()) for path in arquivos
            ):
                continue
            evidencia["copia_byte_a_byte_de_particoes_ativas"] = True
            evidencia["status"] = "cópia de partições ativas verificada; sem manifesto histórico individual"
            candidatos.append({"caminho": pasta.relative_to(raiz).as_posix(), "classe": "copia_de_particoes",
                               "arquivos": [path.name for path in sorted(arquivos)],
                               "bytes": sum(primeira[path.relative_to(data).as_posix()]["bytes"] for path in arquivos),
                               "justificativa": "todos os CSVs têm nome e hash iguais à ativa; anterior validada preservada",
                               "exclusao_executada": False})

        cache_csv = [(data / Path(path), item) for path, item in primeira.items()
                     if item["tipo"] == "arquivo" and _dentro(data / Path(path), caminhos["cache"])
                     and (data / Path(path)).suffix.lower() == ".csv"]
        hashes_cache = defaultdict(list)
        for path, item in cache_csv:
            with path.open("rb") as stream:
                sha = hashlib.file_digest(stream, "sha256").hexdigest()
            hashes_cache[sha].append(item["bytes"])
            if (path.parent != caminhos["cache"] or not re.fullmatch(r"[0-9a-f]{64}", path.stem)
                    or sha not in nomes_ativos.values() or item["mtime_ns"] / 1e9 >= limite):
                continue
            par = path.with_suffix(".json")
            par_info = primeira.get(par.relative_to(data).as_posix())
            if (not par_info or par_info["tipo"] != "arquivo" or par_info["mtime_ns"] / 1e9 >= limite
                    or any(rastreado(p.relative_to(raiz).as_posix()) for p in (path, par))):
                continue
            try:
                cache = _ler_json(par)
                if (cache["csv_sha256"] != sha or not isinstance(cache["qualidade"], dict)
                        or not isinstance(cache["fingerprints"], dict)):
                    continue
            except (ValueError, KeyError, TypeError):
                continue
            candidatos.append({"caminho": path.relative_to(raiz).as_posix(), "classe": "par_de_cache",
                               "pareado_com": par.relative_to(raiz).as_posix(),
                               "bytes": item["bytes"] + par_info["bytes"],
                               "justificativa": "par antigo, CSV idêntico à ativa e checksum interno conferido",
                               "exclusao_executada": False})

        temporarios = [(p, i) for p, i in primeira.items()
                       if i["tipo"] == "arquivo" and (data / p).parent == caminhos["cache"]
                       and re.fullmatch(r"tmp[a-z0-9_]{8}\.tmp", (data / p).name)
                       and i["mtime_ns"] / 1e9 < limite and not rastreado((data / p).relative_to(raiz).as_posix())]
        for rel, item in temporarios:
            candidatos.append({"caminho": (data / rel).relative_to(raiz).as_posix(), "classe": "temporario_orfao",
                               "bytes": item["bytes"], "justificativa": "temporário reconhecido, antigo e fora do Git",
                               "exclusao_executada": False})
        redundancias = {
            "csv_tratados": {
                "arquivos": sum(map(len, hashes_tratados.values())),
                "hashes_distintos": len(hashes_tratados),
                "bytes_logicos": sum(size for values in hashes_tratados.values() for size in values),
                "bytes_repetidos_por_hash_exato": sum((len(values) - 1) * values[0]
                                                       for values in hashes_tratados.values()),
            },
            "csv_cache_iguais_a_tratados": {
                "arquivos": 0,
                "bytes_logicos": 0,
            },
        }
        iguais = [(digest, values) for digest, values in hashes_cache.items() if digest in hashes_tratados]
        redundancias["csv_cache_iguais_a_tratados"] = {
            "arquivos": sum(len(values) for _, values in iguais),
            "bytes_logicos": sum(size for _, values in iguais for size in values),
        }

        segunda, links2 = _inventariar(data)
        if primeira != segunda or links2:
            raise AuditoriaSeguraError("Snapshot CAT mudou durante a leitura; resultados descartados, repita depois.")

    # Categorias Git, PBIP/docs e artefatos são bytes lógicos; diretórios não duplicam arquivos.
    projeto_snapshot, projeto_links = _inventariar(raiz)
    if projeto_links:
        # Links fora de data também são importantes para a segurança, mas o scanner
        # limita seus detalhes aos caminhos ligados ao projeto, sem segui-los.
        raise AuditoriaSeguraError("Link/reparse point ou caminho ilegível detectado na árvore do projeto.")
    buckets = {
        "powerbi": ("powerbi/",), "documentacao": ("docs/",),
        "scripts_testes": ("scripts/", "tests/"), "git": (".git/",),
    }
    complementares = {}
    for nome, prefixos in buckets.items():
        fs = [(p, i) for p, i in projeto_snapshot.items()
              if i["tipo"] == "arquivo" and p.startswith(prefixos)]
        complementares[nome] = {"arquivos": len(fs), "bytes_logicos": sum(i["bytes"] for _, i in fs),
                                "rastreados_git": sum(rastreado(p) for p, _ in fs)}
    outros = [(p, i) for p, i in projeto_snapshot.items()
              if i["tipo"] == "arquivo" and not p.startswith((".git/", "data/", "powerbi/", "docs/", "scripts/", "tests/"))]
    complementares["outros"] = {"arquivos": len(outros), "bytes_logicos": sum(i["bytes"] for _, i in outros),
                                 "rastreados_git": sum(rastreado(p) for p, _ in outros)}
    gerenciadas = tuple(path.relative_to(raiz).as_posix().rstrip("/") + "/"
                        for path in caminhos.values())
    dados_adicionais = [(p, i) for p, i in projeto_snapshot.items()
                        if i["tipo"] == "arquivo" and p.startswith("data/")
                        and not p.startswith(gerenciadas)]
    complementares["data_fora_areas_cat"] = {
        "arquivos": len(dados_adicionais), "bytes_logicos": sum(i["bytes"] for _, i in dados_adicionais),
        "rastreados_git": sum(rastreado(p) for p, _ in dados_adicionais),
    }

    uso = shutil.disk_usage(raiz)
    dados_por_cat["publicacao_ativa"] = {"arquivos": len(ativos), "bytes_logicos": sum(i["bytes"] for _, i in ativos),
                                          "rastreados_git": 0}
    dados_por_cat["publicacoes_anteriores"] = {"arquivos": len(anteriores),
                                                "bytes_logicos": sum(i["bytes"] for _, i in anteriores),
                                                "diretorios": len(anteriores_ids),
                                                "rastreados_git": 0}
    dados_por_cat["arquivos_temporarios"] = {"arquivos": len(temporarios),
                                              "bytes_logicos": sum(i["bytes"] for _, i in temporarios)}
    return {
        "modo": "dry-run somente leitura; não há operação de exclusão",
        "raiz_projeto": str(raiz), "manifesto_ativo": manifesto_path.relative_to(raiz).as_posix(),
        "publicacao_ativa": rel_ativo, "id_publicacao_ativa": current_id,
        "categorias_data": dados_por_cat, "categorias_projeto": complementares,
        "redundancias_por_sha256": redundancias,
        "publicacoes_anteriores": comprovacao_anterior,
        "manifesto_incremental_externo": manifesto_incremental,
        "candidatos_condicionais": sorted(candidatos, key=lambda item: item["caminho"]),
        "economia_maxima_condicional_bytes": sum(x["bytes"] for x in candidatos),
        "economia_temporarios_orfaos_bytes": sum(i["bytes"] for _, i in temporarios),
        "espaco_volume": {"total_bytes": uso.total, "usado_bytes": uso.used, "livre_bytes": uso.free},
        "medida_fisica_alocada": False,
        "observacoes": [
            "Tamanhos de arquivos são lógicos (st_size); bytes físicos alocados por NTFS não foram medidos.",
            "Diretório bruto e manifesto ativo são protegidos e nunca aparecem como candidatos.",
            "Cópias antigas só são candidatas se todos os CSVs forem idênticos aos ativos por nome e hash e houver anterior validada.",
            "Cache pode acelerar reexecução; qualquer limpeza requer validação operacional e aprovação separadas.",
            "Leitura de arquivos fora de data limitou-se ao inventário da árvore Git local do projeto.",
        ],
    }


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Audita armazenamento CAT local; exclusivamente dry-run.")
    parser.add_argument("--projeto", type=Path, default=Path(__file__).resolve().parents[2],
                        help="raiz do repositório (padrão: raiz deste script)")
    parser.add_argument("--temporario-minimo-horas", type=int, default=24)
    args = parser.parse_args(argv)
    if args.temporario_minimo_horas < 1:
        parser.error("--temporario-minimo-horas deve ser pelo menos 1")
    try:
        resultado = auditar(args.projeto, limite_temporario_horas=args.temporario_minimo_horas)
    except (AuditoriaSeguraError, OSError, ValueError, KeyError, json.JSONDecodeError,
            subprocess.CalledProcessError) as exc:
        print(f"Auditoria interrompida: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
