"""Configura e valida o snapshot local do PBIP CAT 2026."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

RAIZ_SCRIPT = Path(__file__).resolve().parents[1]
if str(RAIZ_SCRIPT) not in sys.path:
    sys.path.insert(0, str(RAIZ_SCRIPT))

from scripts.cat.publicacao_dimensional import validar_snapshot, validar_snapshot_v3
from scripts.cat.publicacao_analitica import _verificar_caminho_local


PARAMETRO = "CaminhoPublicacaoCAT"
VERSAO_CONFIG = "cat-powerbi-path-v1"
_PREFIXO_PARAMETRO = b"expression CaminhoPublicacaoCAT = "
_SUFIXO_PARAMETRO = b' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
REGEX_PARAMETRO = re.compile(
    b"(?m)^(" + re.escape(_PREFIXO_PARAMETRO) + b")"
    + b'(?P<valor>"(?:""|[^"' + bytes((13, 10)) + b'])*")'
    + b"(" + re.escape(_SUFIXO_PARAMETRO) + bytes((92, 114, 63)) + b")$"
)
REGEX_SNAPSHOT = re.compile(r"snapshot-[0-9a-f]{24}\Z")
REGEX_SNAPSHOT_V3 = re.compile(r"snapshot-v3-[0-9a-f]{24}\Z")
REGEX_SNAPSHOT_ANY = re.compile(r"snapshot-(?:v3-)?[0-9a-f]{24}\Z")


class ErroConfiguracao(ValueError):
    """Falha segura de resolução ou persistência do snapshot local."""


def localizar_raiz() -> Path:
    return Path(__file__).resolve().parents[1]


def caminhos(raiz: Path) -> tuple[Path, Path, Path]:
    base = raiz / "data" / "analitica" / "cat-dimensional"
    expressao = raiz / "powerbi" / "CAT 2026.SemanticModel" / "definition" / "expressions.tmdl"
    config = base / "caminho-powerbi.local.json"
    return base, expressao, config


def _ler_parametro(conteudo: bytes) -> tuple[re.Match[bytes], str]:
    encontrados = list(REGEX_PARAMETRO.finditer(conteudo))
    if len(encontrados) != 1:
        raise ErroConfiguracao(
            f"Esperava uma declaração compatível de {PARAMETRO}; encontrei {len(encontrados)}. "
            "O arquivo não foi alterado."
        )
    match = encontrados[0]
    literal = match.group("valor")[1:-1].replace(b'""', b'"')
    try:
        return match, literal.decode("utf-8")
    except UnicodeDecodeError as erro:
        raise ErroConfiguracao("O valor atual do parâmetro não está em UTF-8.") from erro


def _literal_tmdl(valor: str) -> bytes:
    if any(ord(c) < 32 for c in valor):
        raise ErroConfiguracao("O caminho do snapshot contém caracteres de controle.")
    return b'"' + valor.replace('"', '""').encode("utf-8") + b'"'


def _sem_reparse(path: Path, raiz: Path, tipo: str | None = None) -> Path:
    try:
        return _verificar_caminho_local(path, raiz, tipo)
    except (OSError, ValueError) as erro:
        raise ErroConfiguracao(f"Caminho local inseguro ou inválido: {path.name}.") from erro


def _manifesto_json(path: Path) -> dict:
    try:
        valor = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as erro:
        raise ErroConfiguracao(f"Manifesto ausente ou inválido: {path.name}.") from erro
    if not isinstance(valor, dict):
        raise ErroConfiguracao(f"Manifesto inválido: {path.name}.")
    return valor


def _validar_snapshot(base: Path, nome: str) -> tuple[Path, dict]:
    eh_v2 = bool(REGEX_SNAPSHOT.fullmatch(nome))
    eh_v3 = bool(REGEX_SNAPSHOT_V3.fullmatch(nome))
    if not (eh_v2 or eh_v3):
        raise ErroConfiguracao("Nome de snapshot inválido; esperado snapshot-[v3-] seguido de 24 caracteres hexadecimais.")
    base = _sem_reparse(base, base.parent.parent.parent, "dir")
    pasta = _sem_reparse(base / nome, base, "dir")
    manifesto = _manifesto_json(_sem_reparse(pasta / "manifesto.json", pasta, "file"))
    if manifesto.get("snapshot") != nome:
        raise ErroConfiguracao("O nome do snapshot não corresponde ao manifesto local.")
    prefixo = "snapshot-v3-" if eh_v3 else "snapshot-"
    if not re.fullmatch(r"[0-9a-f]{64}", str(manifesto.get("identidade_publicacao", ""))) or \
            nome != prefixo + manifesto["identidade_publicacao"][:24]:
        raise ErroConfiguracao("A identidade de publicação não corresponde ao nome do snapshot.")
    try:
        if eh_v3:
            validar_snapshot_v3(pasta, manifesto)
        else:
            validar_snapshot(pasta, manifesto)
    except (OSError, ValueError, KeyError, TypeError) as erro:
        raise ErroConfiguracao(f"Snapshot {nome} reprovado na validação dimensional: {erro}") from erro
    return pasta, manifesto


def _ler_config(path: Path) -> dict | None:
    if not path.exists():
        return None
    try:
        _sem_reparse(path, path.parent, "file")
    except ErroConfiguracao:
        raise ErroConfiguracao("A configuração local precisa ser um arquivo regular, sem link simbólico.")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as erro:
        raise ErroConfiguracao("A configuração local está inválida; preserve-a e revise manualmente.") from erro
    if (not isinstance(cfg, dict) or set(cfg) != {"versao", "snapshot"}
            or cfg.get("versao") != VERSAO_CONFIG
            or not isinstance(cfg.get("snapshot"), str)
            or not REGEX_SNAPSHOT_ANY.fullmatch(cfg["snapshot"])
    ):
        raise ErroConfiguracao("Esquema da configuração local não reconhecido; arquivo preservado.")
    return cfg


def _ativo(base: Path) -> str:
    manifesto = _manifesto_json(_sem_reparse(base / "manifesto.json", base, "file"))
    nome = manifesto.get("snapshot")
    if not isinstance(nome, str):
        raise ErroConfiguracao("O ponteiro dimensional ativo não contém um snapshot.")
    if REGEX_SNAPSHOT_V3.fullmatch(nome):
        raise ErroConfiguracao("Um candidato v3 ainda não pode ser selecionado pelo ponteiro ativo.")
    pasta, manifesto_local = _validar_snapshot(base, nome)
    if manifesto_local != manifesto:
        raise ErroConfiguracao("O ponteiro ativo e o manifesto imutável divergem.")
    return pasta.name


def _desktop_aberto(raiz: Path) -> bool:
    """Bloqueia mutações enquanto qualquer instância do Desktop estiver ativa."""
    if os.name != "nt":
        return False
    comando = (
        "$p=Get-CimInstance Win32_Process -Filter \"Name='PBIDesktop.exe'\";"
        "if($p){$p | Select-Object -ExpandProperty ProcessId | ConvertTo-Json -Compress}"
    )
    try:
        resultado = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", comando],
            capture_output=True, check=True, text=True, encoding="utf-8", timeout=10,
        )
    except (OSError, subprocess.SubprocessError) as erro:
        raise ErroConfiguracao("Não foi possível verificar processos do Power BI Desktop; nenhum arquivo foi alterado.") from erro
    linhas = resultado.stdout.strip()
    if not linhas:
        return False
    try:
        processos = json.loads(linhas)
    except json.JSONDecodeError as erro:
        raise ErroConfiguracao("A consulta de processos do Desktop retornou um estado desconhecido; operação cancelada.") from erro
    return bool(processos)


def _gravar_atomico(path: Path, conteudo: bytes) -> None:
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".config-powerbi-", suffix=".tmp", delete=False) as stream:
            temporario = Path(stream.name)
            stream.write(conteudo)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporario, path)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)


@contextmanager
def _lock_config(path: Path):
    """Serializa leitura/validação e escrita do par TMDL + config local."""
    if path.exists():
        _sem_reparse(path, path.parent, "file")
    stream = path.open("a+b")
    try:
        stream.seek(0, os.SEEK_END)
        if stream.tell() == 0:
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as erro:
                raise ErroConfiguracao("Outra configuração do snapshot está em andamento.") from erro
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as erro:
                raise ErroConfiguracao("Outra configuração do snapshot está em andamento.") from erro
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    finally:
        stream.close()


def _gravar_config(path: Path, snapshot: str) -> None:
    _gravar_atomico(path, _bytes_config(snapshot))


def _bytes_config(snapshot: str) -> bytes:
    return json.dumps({"versao": VERSAO_CONFIG, "snapshot": snapshot}, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


def _restaurar_se_inalterado(path: Path, anterior: bytes | None, esperado: bytes) -> None:
    atual = path.read_bytes() if path.exists() else None
    if atual != esperado:
        raise ErroConfiguracao(f"{path.name} foi alterado externamente durante a recuperação; arquivo preservado.")
    if anterior is None:
        path.unlink()
    else:
        _gravar_atomico(path, anterior)


def _atualizar_declaracao(expressao: Path, raiz: Path, esperado: bytes, valor: str) -> bool:
    if expressao.is_symlink() or not expressao.is_file():
        raise ErroConfiguracao("expressions.tmdl não é um arquivo regular; operação cancelada.")
    primeira_leitura = expressao.read_bytes()
    match, atual = _ler_parametro(primeira_leitura)
    destino = str(Path(valor))
    substituto = match.group(1) + _literal_tmdl(destino) + match.group(3)
    novo = primeira_leitura[:match.start()] + substituto + primeira_leitura[match.end():]
    if atual == destino:
        return False
    if primeira_leitura != esperado:
        raise ErroConfiguracao("expressions.tmdl mudou durante a validação; preserve as alterações e tente novamente.")
    # A segunda leitura reduz o risco de sobrescrever uma edição concorrente.
    if expressao.read_bytes() != primeira_leitura:
        raise ErroConfiguracao("expressions.tmdl foi alterado simultaneamente; arquivo preservado.")
    if _desktop_aberto(raiz):
        raise ErroConfiguracao("Feche o PBIP CAT 2026 no Power BI Desktop e execute novamente.")
    _gravar_atomico(expressao, novo)
    return True


def _configurar_bloqueado(raiz: Path, *, snapshot_explicito: str | None = None, verificar: bool = False) -> dict:
    raiz = raiz.resolve(strict=True)
    base, expressao, config_path = caminhos(raiz)
    base = _sem_reparse(base, raiz, "dir")
    expressao = _sem_reparse(expressao, raiz, "file")
    config_path = base / config_path.name
    local = _ler_config(config_path)
    conteudo_inicial = expressao.read_bytes()
    match, caminho_atual = _ler_parametro(conteudo_inicial)

    if verificar:
        if snapshot_explicito:
            raise ErroConfiguracao("--verificar não aceita --snapshot.")
        if local is None:
            raise ErroConfiguracao("Não existe configuração local. Execute scripts/configurar_powerbi.py.")
        escolhido = local["snapshot"]
    elif snapshot_explicito:
        escolhido = snapshot_explicito
    elif local is not None:
        escolhido = local["snapshot"]
    else:
        escolhido = _ativo(base)

    pasta, manifesto = _validar_snapshot(base, escolhido)
    caminho_resolvido = str(pasta.resolve(strict=True))
    if caminho_atual and Path(caminho_atual).resolve(strict=False) != pasta.resolve(strict=True):
        if snapshot_explicito is None:
            raise ErroConfiguracao(
                "O parâmetro atual aponta para outro caminho. Use --snapshot NOME para trocar explicitamente, "
                "ou restaure a configuração local sem descartar alterações."
            )
    if verificar:
        if Path(caminho_atual).resolve(strict=False) != pasta.resolve(strict=True):
            raise ErroConfiguracao("O parâmetro do PBIP diverge da configuração local.")
        return {"status": "válido", "snapshot": escolhido, "registros": manifesto["registros"]}

    config_novo = _bytes_config(escolhido)
    config_anterior = config_path.read_bytes() if config_path.exists() else None
    tmdl_novo = conteudo_inicial[:match.start()] + match.group(1) + _literal_tmdl(caminho_resolvido) + match.group(3) + conteudo_inicial[match.end():]
    precisa_escrever = tmdl_novo != conteudo_inicial or config_anterior != config_novo
    if precisa_escrever and _desktop_aberto(raiz):
        raise ErroConfiguracao("Feche o PBIP CAT 2026 no Power BI Desktop e execute novamente.")
    atualizado = False
    config_gravada = False
    try:
        atualizado = _atualizar_declaracao(expressao, raiz, conteudo_inicial, caminho_resolvido)
        if config_anterior != config_novo:
            _gravar_config(config_path, escolhido)
            config_gravada = True
    except Exception as erro:
        recuperacao = []
        try:
            if tmdl_novo != conteudo_inicial and expressao.read_bytes() == tmdl_novo:
                _restaurar_se_inalterado(expressao, conteudo_inicial, tmdl_novo)
        except (OSError, ErroConfiguracao) as falha:
            recuperacao.append(str(falha))
        try:
            if config_gravada or (config_path.exists() and config_path.read_bytes() == config_novo and config_anterior != config_novo):
                _restaurar_se_inalterado(config_path, config_anterior, config_novo)
        except (OSError, ErroConfiguracao) as falha:
            recuperacao.append(str(falha))
        detalhe = f"Configuração não concluída: {erro}"
        if recuperacao:
            detalhe += " Recuperação parcial: " + " ".join(recuperacao)
        raise ErroConfiguracao(detalhe) from erro
    ativo = _manifesto_json(base / "manifesto.json").get("snapshot")
    return {
        "status": "configurado" if atualizado else "já configurado",
        "snapshot": escolhido,
        "snapshot_ativo": ativo,
        "atualizacao_explicita_necessaria": ativo != escolhido,
        "registros": manifesto["registros"],
        "caminho_local": caminho_resolvido,
    }


def configurar(raiz: Path, *, snapshot_explicito: str | None = None, verificar: bool = False) -> dict:
    raiz = raiz.resolve(strict=True)
    base, _, _ = caminhos(raiz)
    base = _sem_reparse(base, raiz, "dir")
    lock = base / ".configurar-powerbi.lock"
    with _lock_config(lock):
        return _configurar_bloqueado(raiz, snapshot_explicito=snapshot_explicito, verificar=verificar)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida e persiste o snapshot local do PBIP CAT 2026.")
    parser.add_argument("--snapshot", help="seleciona explicitamente um snapshot imutável pelo nome")
    parser.add_argument("--verificar", action="store_true", help="confere configuração local, TMDL e hashes sem alterar parâmetro ou seleção")
    args = parser.parse_args(argv)
    try:
        resultado = configurar(localizar_raiz(), snapshot_explicito=args.snapshot, verificar=args.verificar)
    except (ErroConfiguracao, OSError, ValueError, KeyError) as erro:
        print(f"Configuração do Power BI bloqueada: {erro}", file=sys.stderr)
        return 1
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
