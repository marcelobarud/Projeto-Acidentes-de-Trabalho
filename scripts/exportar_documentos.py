"""Reconstrói Ultimos_Documentos a partir dos documentos do HEAD local."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import NamedTuple
import zipfile


PROJECT = "Acidentes de Trabalho"
DESTINATION = "docs/Ultimos_Documentos"
ARCHIVE = "docs/Ultimos_Documentos.zip"
MANIFEST = "COMMIT.md"
MANIFEST_HEADER = "# Exportação documental por commit\n"
DOC_EXTENSIONS = {".md", ".markdown", ".rst", ".adoc", ".asciidoc", ".txt", ".pdf", ".docx", ".odt", ".pptx"}
STRUCTURED_DOCUMENTS = {
    "docs/design/fase-4-2-4/paleta-sistema.json",
    "docs/design/fase-4-2-4/tema-power-bi-experimental.json",
    "docs/dados/amostras-cat.json",
    "docs/dados/inventario-cat.json",
    "docs/dados/qualidade-cat-piloto.json",
    "docs/dados/qualidade-cat-2026.json",
    "docs/dados/cenarios-cat-2026.json",
}
IMAGE_DOCUMENTS = {
    "docs/design/fase-4-2-4/backgrounds/base.svg",
    "docs/design/fase-4-2-4/backgrounds/base.png",
    "docs/design/capturas/proposta-a.png",
    "docs/design/capturas/proposta-b.png",
    "docs/design/capturas/proposta-c.png",
    "docs/design/capturas/refinamento-a.png",
    "docs/design/capturas/refinamento-b.png",
    "docs/design/capturas/refinamento-c.png",
    "docs/design/capturas/refinamento-a-detalhe.png",
    "docs/design/capturas/refinamento-b-detalhe.png",
    "docs/design/capturas/refinamento-c-detalhe.png",
    "docs/design/capturas/consolidada.png",
    "docs/design/capturas/consolidada-menu.png",
    "docs/design/capturas/consolidada-filtros.png",
    "docs/design/capturas/menu-recolhido.png",
    "docs/design/capturas/menu-expandido.png",
    "docs/design/capturas/menu-navegacao.png",
    "docs/design/capturas/visao-geral-recolhido.png",
    "docs/design/capturas/visao-geral-expandido.png",
    "docs/design/capturas/fase-4-2-2-pagina.png",
    "docs/design/capturas/fase-4-2-2-filtro.png",
    "docs/design/capturas/fase-4-2-2-detalhes.png",
    "docs/design/capturas/fase-4-2-2-cartoes.png",
    "docs/design/consolidacao/fundo-comum.svg",
    "docs/design/consolidacao/fundo-comum.png",
    "docs/design/consolidacao/icones.svg",
}
ROOT_TEXT_DOCS = {"readme", "agents", "license", "licence", "contributing", "changelog", "security", "code_of_conduct"}
WEB_DOCUMENTS = {
    "web/README.md",
    "web/arquitetura.md",
    "web/avaliacao-comparativa.md",
    "web/direcao-visual.md",
    "web/equivalencia-analitica.md",
}
SENSITIVE_NAMES = {"secret", "secrets", "segredo", "segredos", "credentials", "credenciais", "tokens",
                   "microdados", "brutos", "raw", "temporarios", "tmp", "backup", "backups"}
REGULAR_GIT_MODES = {"100644", "100755"}
WINDOWS_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?\Z", re.I)


class Change(NamedTuple):
    status: str
    old: str
    new: str
    mode: str
    blob: str


def git(root, *arguments, allowed=(0,)):
    result = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, check=False)
    if result.returncode not in allowed:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Git {arguments[0]} falhou ({result.returncode}). {detail}")
    return result.stdout


def current_revision(root):
    head = git(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    branch = git(root, "symbolic-ref", "--quiet", "--short", "HEAD", allowed=(0, 1))
    return head, branch.decode("utf-8").strip() or "HEAD destacado"


def changes_in_commit(root, head, parent):
    options = ("--raw", "--abbrev=64", "-z", "--find-renames", "--no-ext-diff")
    if parent:
        raw = git(root, "diff", *options, parent, head, "--")
    else:
        raw = git(root, "diff-tree", "--root", "--no-commit-id", "-r", *options, head, "--")
    tokens = iter(raw.decode("utf-8").rstrip("\0").split("\0")) if raw else ()
    for header in tokens:
        _, mode, _, blob, status = header.split()
        first = next(tokens)
        second = next(tokens) if status[0] in ("R", "C") else first
        yield Change(status[0], first, second, mode, blob)


def is_document(name):
    path = PurePosixPath(name)
    parts = path.parts
    if (len(parts) >= 2 and parts[0].casefold() == "docs"
            and parts[1].casefold() in {"ultimos_documentos", "ultimos_documentos.zip"}):
        return False
    if any(part.startswith(".") or part.split(".")[0].casefold() in SENSITIVE_NAMES for part in parts):
        return False
    if name in STRUCTURED_DOCUMENTS or name in WEB_DOCUMENTS:
        return True
    if name in IMAGE_DOCUMENTS:
        return True
    if len(parts) == 1:
        if path.stem.casefold() in ROOT_TEXT_DOCS and path.suffix.lower() in DOC_EXTENSIONS | {""}:
            return True
        return path.suffix.lower() in {".md", ".markdown", ".rst", ".adoc", ".asciidoc"}
    return parts[0] == "docs" and path.suffix.lower() in DOC_EXTENSIONS


def safe_parts(name):
    parts = name.split("/")
    for part in parts:
        if (not part or part in (".", "..") or part.endswith((" ", "."))
                or any(ord(char) < 32 or char in '<>:"\\|?*' for char in part)
                or WINDOWS_DEVICE.fullmatch(part)):
            raise ValueError(f"Caminho incompatível com a exportação no Windows: {name!r}")
    if len(parts) == 1 and parts[0].casefold() == MANIFEST.casefold():
        raise ValueError(f"{MANIFEST} na raiz é reservado ao manifesto da exportação.")
    return parts


def markdown_path(name):
    fence = "`" * (max((len(run) for run in re.findall(r"`+", name)), default=0) + 1)
    return f"{fence} {name} {fence}"


def collect(change_set):
    entries = {label: [] for label in ("Adicionados", "Modificados", "Renomeados", "Excluídos")}
    files = {}
    prefixes = {}
    for change in change_set:
        old_doc, new_doc = is_document(change.old), is_document(change.new)
        if change.status == "R" and (old_doc or new_doc):
            entries["Renomeados"].append(f"{markdown_path(change.old)} → {markdown_path(change.new)}")
            if old_doc and not new_doc:
                entries["Excluídos"].append(markdown_path(change.old))
        elif change.status == "D" and old_doc:
            entries["Excluídos"].append(markdown_path(change.old))
        elif new_doc:
            label = "Adicionados" if change.status in ("A", "C") else "Modificados"
            entries[label].append(markdown_path(change.new))
        if new_doc and change.status != "D":
            parts = safe_parts(change.new)
            for depth in range(1, len(parts) + 1):
                spelling = "/".join(parts[:depth])
                alias = prefixes.setdefault(spelling.casefold(), spelling)
                if alias != spelling:
                    raise ValueError(f"Caminhos com a mesma grafia no Windows: {alias!r} e {spelling!r}")
            if change.mode not in REGULAR_GIT_MODES:
                raise ValueError(f"Documento não é um arquivo regular no HEAD: {change.new!r}")
            files[change.new] = change.blob
    return entries, files


def manifest_body(head, parent, branch, commit_date, message, entries, count):
    lines = [
        MANIFEST_HEADER.rstrip(), "", f"- Projeto: {PROJECT}", f"- Branch: {markdown_path(branch)}",
        f"- Commit: `{head}`", f"- Primeiro pai: `{parent}`" if parent else "- Primeiro pai: nenhum",
        f"- Data do commit: {commit_date}", f"- Quantidade de documentos exportados: {count}", "",
        "## Mensagem do commit", "",
        *(f"> {line}" for line in message.splitlines()), "",
    ]
    if not any(entries.values()):
        lines.extend(["O commit não contém alterações documentais.", ""])
    for label, items in entries.items():
        lines.extend([f"## Documentos {label.lower()}", "", *(f"- {item}" for item in items or ["Nenhum."]), ""])
    return "\n".join(lines) + "\n"


def file_kind(path):
    """Rejeita links, junctions e pontos de nova análise antes de ler ou mover."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Link ou ponto de nova análise no destino: {path}")
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    raise ValueError(f"Tipo de arquivo inesperado no destino: {path}")


def inspect_tree(directory):
    files, folders = set(), set()
    for child in directory.iterdir():
        if file_kind(child) == "directory":
            folders.add(child)
            child_files, child_folders = inspect_tree(child)
            files.update(child_files)
            folders.update(child_folders)
        else:
            files.add(child)
    return files, folders


def existing_export(root, destination, head):
    docs = root / "docs"
    docs_kind = file_kind(docs)
    if (destination != root / Path(DESTINATION)
            or docs_kind not in (None, "directory")
            or (docs_kind == "directory" and docs.resolve(strict=True) != docs)
            or any(path.name.casefold() == "docs" and path.name != "docs" for path in root.iterdir())):
        raise ValueError(f"Diretório de exportação inválido: {destination}")
    names = git(root, "ls-files", "-z") + git(root, "ls-tree", "-r", "--name-only", "-z", head)
    tracked = names.decode("utf-8").split("\0")
    reserved = DESTINATION.casefold()
    archive_reserved = ARCHIVE.casefold()
    if any(name.casefold() == "docs"
           or (name.casefold().startswith("docs/") and not name.startswith("docs/")) for name in tracked):
        raise ValueError("Há um caminho rastreado incompatível com o diretório docs/.")
    if any(name.casefold() == reserved or name.casefold().startswith(reserved + "/")
           or name.casefold() == archive_reserved or name.casefold().startswith(archive_reserved + "/")
           for name in tracked):
        raise ValueError("Os artefatos de exportação têm conteúdo rastreado pelo Git.")
    if docs_kind == "directory":
        for path in docs.iterdir():
            if (path.name.casefold() == "ultimos_documentos" and path.name != "Ultimos_Documentos"):
                raise ValueError("Há uma pasta com grafia alternativa ao destino docs/Ultimos_Documentos.")
            if (path.name.casefold() == "ultimos_documentos.zip" and path.name != "Ultimos_Documentos.zip"):
                raise ValueError("Há um arquivo com grafia alternativa ao destino docs/Ultimos_Documentos.zip.")
    if not git(root, "check-ignore", "--", f"{DESTINATION}/", allowed=(0, 1)):
        raise ValueError(f"{DESTINATION}/ deve estar ignorada pelo Git.")
    if not git(root, "check-ignore", "--", ARCHIVE, allowed=(0, 1)):
        raise ValueError(f"{ARCHIVE} deve estar ignorado pelo Git.")
    kind = file_kind(destination)
    if kind is None:
        return set(), set()
    if kind != "directory" or destination.resolve(strict=True) != destination:
        raise ValueError(f"Destino precisa ser uma pasta local regular: {destination}")
    files, folders = inspect_tree(destination)
    manifest = destination / MANIFEST
    if files or folders:
        if manifest not in files or not manifest.read_bytes().startswith(MANIFEST_HEADER.encode("utf-8")):
            raise ValueError(f"Pasta não vazia sem manifesto de exportação reconhecido: {destination}")
    return files, folders


def validate_existing_archive(archive):
    kind = file_kind(archive)
    if kind is None:
        return None
    if kind != "file":
        raise ValueError(f"ZIP de exportação precisa ser um arquivo regular: {archive}")
    try:
        with zipfile.ZipFile(archive, "r") as zipped:
            names = zipped.namelist()
            if len(names) != len(set(names)) or MANIFEST not in names:
                raise ValueError(f"ZIP de exportação existente não reconhecido: {archive}")
            for name in names:
                if name != MANIFEST:
                    safe_parts(name)
            marker = MANIFEST_HEADER.encode("utf-8")
            with zipped.open(MANIFEST) as manifest:
                if manifest.read(len(marker)) != marker:
                    raise ValueError(f"ZIP de exportação existente não reconhecido: {archive}")
            return True
    except (zipfile.BadZipFile, RuntimeError) as error:
        raise ValueError(f"ZIP de exportação existente inválido: {archive}") from error


def write_archive(source, archive):
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            relative = path.relative_to(source).as_posix()
            zipped.write(path, relative)


def archive_matches(archive, contents, manifest_bytes):
    try:
        with zipfile.ZipFile(archive, "r") as zipped:
            names = zipped.namelist()
            expected = set(contents) | {MANIFEST}
            if len(names) != len(set(names)) or set(names) != expected:
                return False
            for name in names:
                payload = manifest_bytes if name == MANIFEST else contents[name]
                if zipped.getinfo(name).file_size != len(payload) or zipped.read(name) != payload:
                    return False
            return True
    except (OSError, zipfile.BadZipFile, RuntimeError, KeyError):
        return False


@contextmanager
def export_lock(root):
    git_dir = Path(git(root, "rev-parse", "--absolute-git-dir").decode("utf-8").strip()).resolve(strict=True)
    lock = git_dir / "codex-exportacao-documental.lock"
    file_kind(lock)
    with lock.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream, fcntl.LOCK_EX)
        # Fechar o descritor libera o bloqueio inclusive após exceções.
        yield


def export(root):
    with export_lock(root):
        return export_locked(root)


def export_locked(root):
    head, branch = current_revision(root)
    ancestry, commit_date, message = git(root, "show", "-s", "--format=%P%x00%cI%x00%B", head).decode(
        "utf-8").split("\0", 2)
    parent = ancestry.split()[0] if ancestry else None
    entries, blobs = collect(changes_in_commit(root, head, parent))
    contents = {name: git(root, "cat-file", "blob", blob) for name, blob in blobs.items()}
    prefix = manifest_body(head, parent, branch, commit_date, message.strip(), entries, len(contents))
    prefix = (prefix + "- Data da exportação (UTC): ").encode("utf-8")
    destination = root / Path(DESTINATION)
    archive = root / Path(ARCHIVE)
    old_files, old_folders = existing_export(root, destination, head)
    old_archive = validate_existing_archive(archive)
    manifest = destination / MANIFEST
    expected_files = {destination.joinpath(*safe_parts(name)): payload for name, payload in contents.items()}
    expected_folders = {parent for path in expected_files for parent in path.parents if destination in parent.parents}

    def relative_names(paths):
        return {path.relative_to(destination).as_posix() for path in paths}

    if (relative_names(old_files) == contents.keys() | {MANIFEST}
            and relative_names(old_folders) == relative_names(expected_folders)
            and all(path.read_bytes() == payload for path, payload in expected_files.items())):
        old_manifest = manifest.read_bytes()
        if old_manifest.startswith(prefix) and re.fullmatch(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00\n",
                                                           old_manifest[len(prefix):]):
            if old_archive is not None and archive_matches(archive, contents, old_manifest):
                if current_revision(root) != (head, branch):
                    raise RuntimeError("O HEAD ou a branch mudou durante a exportação. Execute novamente.")
                return head, len(contents), False

    temp = Path(tempfile.mkdtemp(prefix=".exportacao-docs-", dir=root))
    replacement, backup = temp / "novo", temp / "anterior"
    archive_replacement, archive_backup = temp / "novo.zip", temp / "anterior.zip"
    keep_backup = False
    try:
        replacement.mkdir()
        for name, payload in contents.items():
            target = replacement.joinpath(*safe_parts(name))
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as file:
                file.write(payload)
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        manifest_bytes = prefix + timestamp.encode("ascii") + b"\n"
        (replacement / MANIFEST).write_bytes(manifest_bytes)
        write_archive(replacement, archive_replacement)
        if not archive_matches(archive_replacement, contents, manifest_bytes):
            raise RuntimeError("O ZIP temporário não corresponde à pasta de exportação.")
        existing_export(root, destination, head)
        validate_existing_archive(archive)
        if current_revision(root) != (head, branch):
            raise RuntimeError("O HEAD ou a branch mudou durante a exportação. Execute novamente.")
        published_directory = False
        published_archive = False
        try:
            if file_kind(destination.parent) is None:
                destination.parent.mkdir()
            if file_kind(destination) is not None:
                destination.rename(backup)
            if file_kind(archive) is not None:
                archive.rename(archive_backup)
            replacement.rename(destination)
            published_directory = True
            archive_replacement.rename(archive)
            published_archive = True
            if current_revision(root) != (head, branch):
                raise RuntimeError("O HEAD ou a branch mudou durante a exportação. Execute novamente.")
        except BaseException:
            try:
                if published_archive:
                    archive.rename(archive_replacement)
                if archive_backup.exists():
                    archive_backup.rename(archive)
                if published_directory:
                    destination.rename(replacement)
                if backup.exists():
                    backup.rename(destination)
            except OSError as error:
                keep_backup = True
                raise RuntimeError(f"Falha ao restaurar a exportação. Confira o diretório {temp}.") from error
            raise
    finally:
        if not keep_backup:
            shutil.rmtree(temp)
    return head, len(contents), True


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        root = Path(__file__).resolve(strict=True).parent.parent
        git_root = Path(git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve(strict=True)
        if root != git_root:
            raise ValueError("O script deve estar em scripts/ na raiz do repositório.")
        head, count, changed = export(root)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Exportação falhou: {error}", file=sys.stderr)
        return 1
    state = "atualizada" if changed else "já atualizada"
    print(f"{DESTINATION}/ e {ARCHIVE} {state} para {head}. Documentos: {count}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
