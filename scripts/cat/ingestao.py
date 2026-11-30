"""Ingere arquivos oficiais da CAT sem modificar os objetos de origem."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import file_digest
from http.client import IncompleteRead
import json
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import zipfile


HOST_OFICIAL = "armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com"
VERSAO_INGESTAO = "1"
CHUNK_SIZE = 1024 * 1024
RESOURCE_ID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\Z")
COMPETENCIA = re.compile(r"20\d{2}-(0[1-9]|1[0-2])\Z")


class RedirectOfficialOnly(HTTPRedirectHandler):
    """Segue redirecionamentos somente dentro do host oficial dos arquivos."""

    def redirect_request(self, request, response, code, message, headers, new_url):
        try:
            _url_oficial(new_url)
        except ValueError as error:
            raise ValueError(f"Redirecionamento para host não autorizado: {new_url}") from error
        return super().redirect_request(request, response, code, message, headers, new_url)


def _url_oficial(value: str) -> None:
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.hostname != HOST_OFICIAL or parsed.username
            or parsed.password or parsed.port not in (None, 443) or parsed.fragment):
        raise ValueError(f"URL fora da origem oficial permitida: {value}")


def _recursos(inventario: Path, competencias: list[str]) -> list[dict]:
    if not competencias or len(set(competencias)) != len(competencias):
        raise ValueError("Informe competências únicas no formato AAAA-MM.")
    if any(not COMPETENCIA.fullmatch(value) for value in competencias):
        raise ValueError("Competência inválida. Use o formato AAAA-MM.")
    try:
        catalogos = json.loads(inventario.read_text(encoding="utf-8"))["catalogos"]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError(f"Inventário CAT inválido ou indisponível: {inventario}") from error

    encontrados = {}
    for catalogo in catalogos:
        for recurso in catalogo.get("resources", []):
            competencia = recurso.get("competencia_nominal_mensal")
            if competencia in competencias:
                if competencia in encontrados:
                    raise ValueError(f"Mais de um recurso mensal encontrado para {competencia}.")
                resource_id = recurso.get("resource_id", "")
                if not RESOURCE_ID.fullmatch(resource_id):
                    raise ValueError(f"Identificador de recurso inválido para {competencia}.")
                url = recurso.get("url", "")
                _url_oficial(url)
                encontrados[competencia] = {
                    "catalogo": catalogo["catalog_key"],
                    "recurso": resource_id,
                    "nome": recurso["name_original"],
                    "competencia": competencia,
                    "url": url,
                    "arquivo_original": Path(unquote(urlsplit(url).path)).name,
                    "metadados_fonte": {
                        "criado": recurso.get("created"),
                        "metadados_modificados": recurso.get("metadata_modified"),
                        "ultima_modificacao_objeto": recurso.get("availability_probe", {}).get("head_last_modified"),
                        "bytes_informados": recurso.get("declared_size_bytes"),
                        "sha256_perfil_historico": recurso.get("sha256_observado"),
                        "base_tamanho_servido": recurso.get("effective_size_basis"),
                    },
                }
    faltantes = sorted(set(competencias) - encontrados.keys())
    if faltantes:
        raise ValueError(f"Competência(s) ausente(s) no inventário: {', '.join(faltantes)}.")
    return [encontrados[competencia] for competencia in sorted(competencias)]


def _hash(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _validar_zip(path: Path) -> None:
    if not zipfile.is_zipfile(path):
        raise ValueError(f"O objeto CAT não é um ZIP válido: {path.name}")
    try:
        with zipfile.ZipFile(path) as archive:
            csv_members = []
            for member in archive.infolist():
                parts = Path(member.filename.replace("\\", "/")).parts
                if member.filename.startswith(("/", "\\")) or ".." in parts:
                    raise ValueError(f"Caminho inseguro dentro do ZIP: {member.filename}")
                if not member.is_dir() and member.filename.lower().endswith(".csv"):
                    csv_members.append(member)
            if len(csv_members) != 1:
                raise ValueError("Cada recurso piloto deve conter exatamente um CSV.")
            corrupt = archive.testzip()
            if corrupt is not None:
                raise ValueError(f"Falha de CRC no membro {corrupt}.")
    except (zipfile.BadZipFile, OSError, RuntimeError) as error:
        raise ValueError(f"Arquivo ZIP CAT corrompido: {path.name}") from error


def _metadata_record(source: dict, path: Path, digest: str, size: int, collected: str) -> dict:
    return {
        **source,
        "sha256": digest,
        "bytes": size,
        "coleta_utc": collected,
        "caminho": str(path.resolve()),
        "versao_ingestao": VERSAO_INGESTAO,
    }


def _write_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _cached(source: dict, resource_dir: Path) -> dict | None:
    pointer = resource_dir / "atual.json"
    if not pointer.exists():
        return None
    try:
        record = json.loads(pointer.read_text(encoding="utf-8"))
        path = Path(record["caminho"])
        if (record["recurso"] != source["recurso"] or not path.is_file()
                or path.is_symlink() or path.resolve().parent != resource_dir.resolve()
                or path.name != f"{record['sha256']}.zip"):
            raise ValueError(f"Referência inválida no manifesto local: {pointer}")
        if path.stat().st_size != record["bytes"] or _hash(path) != record["sha256"]:
            raise ValueError(f"Arquivo bruto alterado ou incompleto: {path}")
        _validar_zip(path)
        return {**record, **source, "caminho": path.resolve()}
    except (KeyError, json.JSONDecodeError, OSError, TypeError) as error:
        raise ValueError(f"Cache CAT inconsistente: {pointer}") from error


@contextmanager
def _lock(directory: Path):
    lock_path = directory / ".ingestao.lock"
    with lock_path.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            while True:
                try:
                    stream.seek(0)
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.1)
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def _download(url: str, target: Path) -> tuple[int, str, str | None, str | None]:
    _url_oficial(url)
    opener = build_opener(RedirectOfficialOnly)
    request = Request(url, headers={"User-Agent": "acidentes-de-trabalho-pipeline/1.0"})
    try:
        with opener.open(request, timeout=60) as response, target.open("wb") as output:
            _url_oficial(response.geturl())
            status = response.status if hasattr(response, "status") else response.getcode()
            if status != 200:
                raise ValueError(f"Download oficial respondeu HTTP {status}; esperado HTTP 200.")
            content_length = response.headers.get("Content-Length")
            last_modified = response.headers.get("Last-Modified")
            digest = hashlib.sha256()
            size = 0
            while chunk := response.read(CHUNK_SIZE):
                output.write(chunk)
                digest.update(chunk)
                size += len(chunk)
            output.flush()
            os.fsync(output.fileno())
    except (HTTPError, URLError, TimeoutError, OSError, IncompleteRead) as error:
        raise OSError(f"Falha ao baixar recurso oficial {url}: {error}") from error
    if size == 0:
        raise ValueError("O servidor devolveu um arquivo vazio.")
    if content_length and int(content_length) != size:
        raise ValueError(f"Download incompleto: esperados {content_length} bytes, recebidos {size}.")
    return size, digest.hexdigest(), content_length, last_modified


def _registrar(source: dict, brutos: Path, *, local: Path | None, atualizar: bool, somente_cache: bool) -> dict:
    resource_dir = brutos / source["competencia"] / source["recurso"]
    resource_dir.mkdir(parents=True, exist_ok=True)
    if resource_dir.resolve() != resource_dir:
        raise ValueError("Diretório do recurso CAT aponta para outro caminho.")
    cached = None
    previous = None
    try:
        cached = _cached(source, resource_dir)
    except ValueError:
        if not atualizar:
            raise
        try:
            previous = json.loads((resource_dir / "atual.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = None
    expected_local_hash = source["metadados_fonte"].get("sha256_perfil_historico")
    if cached is not None and not atualizar:
        return cached
    if somente_cache:
        raise FileNotFoundError(f"Não há arquivo bruto íntegro em cache para {source['competencia']}.")

    descriptor, temporary_name = tempfile.mkstemp(prefix=".download-cat-", suffix=".tmp", dir=resource_dir)
    os.close(descriptor)
    temporary = Path(temporary_name)
    try:
        if local is not None and expected_local_hash:
            if not local.is_file():
                raise OSError(f"Arquivo local CAT não encontrado: {local}")
            with local.open("rb") as source_file, temporary.open("wb") as destination:
                shutil.copyfileobj(source_file, destination, CHUNK_SIZE)
            origin = "arquivo_local_fornecido"
            content_length = None
            size = temporary.stat().st_size
            digest = _hash(temporary)
            if digest != expected_local_hash:
                raise ValueError(
                    f"Hash do arquivo local difere do perfil oficial conhecido para {source['competencia']}."
                )
            last_modified = None
        else:
            size, digest, content_length, last_modified = _download(source["url"], temporary)
            origin = "download_oficial"

        _validar_zip(temporary)
        target = resource_dir / f"{digest}.zip"
        if target.is_symlink():
            raise ValueError("Arquivo de cache CAT não pode ser um link.")
        if target.exists():
            if target.stat().st_size == size and _hash(target) == digest:
                temporary.unlink()
            else:
                os.replace(temporary, target)
        else:
            os.replace(temporary, target)
        prior_version = cached or previous
        collected = (
            prior_version.get("coleta_utc")
            if prior_version is not None and prior_version.get("sha256") == digest
            else None
        ) or datetime.now(timezone.utc).isoformat(timespec="seconds")
        record = _metadata_record(source, target, digest, size, collected)
        record["origem_ingestao"] = origin
        record["content_length_http"] = content_length
        record["last_modified_http"] = last_modified
        if prior_version is not None and prior_version.get("sha256") == digest:
            record["checado_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if cached is None:
                record["cache_reparado"] = True
        record["bytes_perfil_historico"] = source["metadados_fonte"].get("bytes_informados")
        _write_json(resource_dir / f"{digest}.json", record)
        _write_json(resource_dir / "atual.json", record)
        return {**record, "caminho": target.resolve()}
    finally:
        temporary.unlink(missing_ok=True)


def ingestir(
    inventario: Path,
    brutos: Path,
    competencias: list[str],
    *,
    fontes_locais: dict[str, Path] | None = None,
    atualizar: bool = False,
    somente_cache: bool = False,
) -> list[dict]:
    """Baixa ou reutiliza lotes mensais oficiais e registra sua proveniência.

    ``fontes_locais`` mapeia competências para ZIPs oficiais previamente obtidos.
    Reexecuções comuns conferem o hash e reutilizam o conteúdo registrado no cache.
    ``atualizar=True`` consulta a fonte novamente e conserva versões anteriores.
    ``somente_cache=True`` impede download e importação de fontes locais.
    """
    brutos = Path(brutos).resolve()
    brutos.mkdir(parents=True, exist_ok=True)
    recursos = _recursos(Path(inventario), competencias)
    fontes_locais = {key: Path(value).resolve() for key, value in (fontes_locais or {}).items()}
    if somente_cache and fontes_locais:
        raise ValueError("fontes_locais não pode ser usado com somente_cache=True.")
    extras = set(fontes_locais) - set(competencias)
    if extras:
        raise ValueError(f"Fontes locais sem competência selecionada: {', '.join(sorted(extras))}.")
    with _lock(brutos):
        return [
            _registrar(
                resource,
                brutos,
                local=fontes_locais.get(resource["competencia"]),
                atualizar=atualizar,
                somente_cache=somente_cache,
            )
            for resource in recursos
        ]
