"""Identifica a publicação homologada e abre somente os CSVs usados pela Web."""

import hashlib
import json
import os
from pathlib import Path

import duckdb

WEB = Path(__file__).resolve().parents[1]
SNAPSHOT = "snapshot-v3-e1149bf47c195f5c515ab2fb"
IDENTITY = "e1149bf47c195f5c515ab2fbe88dd4dfa7b2e9de4cf505e95b53b2d40f63dfb6"
MANIFEST_HASH = "9b610de5b6d5e1e400e1abf32ff14e7541a4a90a93aa0caf0c97205efb6aac3e"
DEFAULT_PATH = WEB.parent / "data" / "analitica" / "cat-dimensional" / SNAPSHOT

TABLES = ("FatoCAT", "DimAnatomia", "DimTipoAcidente", "DimCNAE", "DimCBO",
          "DimUFEmpregador", "DimSexo", "DimFaixaEtaria")
TYPES = {
    "FatoCAT": {"data_acidente": "DATE", "data_emissao_cat": "DATE", "chave_anatomica": "BIGINT"},
    "DimAnatomia": {"Chave": "BIGINT", "OrdemAnatomica": "INTEGER"},
}


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_snapshot(path: Path) -> dict:
    try:
        manifest_bytes = (path / "manifesto.json").read_bytes()
        if hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST_HASH:
            raise ValueError("O manifesto não corresponde ao snapshot v3 homologado.")
        manifest = json.loads(manifest_bytes)
        if manifest["snapshot"] != SNAPSHOT or manifest["identidade_publicacao"] != IDENTITY:
            raise ValueError("A identidade da publicação não corresponde ao baseline.")
        for table, metadata in manifest["tabelas"].items():
            file = path / f"{table}.csv"
            if file.stat().st_size != metadata["bytes"] or digest(file) != metadata["sha256"]:
                raise ValueError(f"Falha de integridade em {table}.csv.")
    except OSError as exc:
        raise ValueError(
            "Snapshot incompleto ou inacessível. Confira a pasta indicada em CAT_SNAPSHOT_DIR."
        ) from exc
    return manifest


def connect(path: Path | None = None) -> duckdb.DuckDBPyConnection:
    if path is None:
        path = Path(os.environ.get("CAT_SNAPSHOT_DIR") or DEFAULT_PATH)
    path = path.resolve()
    manifest = validate_snapshot(path)
    database = duckdb.connect(config={"threads": "2", "memory_limit": "1GB", "temp_directory": ""})
    try:
        for table in TABLES:
            columns = {name: TYPES.get(table, {}).get(name, "VARCHAR")
                       for name in manifest["tabelas"][table]["colunas"]}
            file = (path / f"{table}.csv").as_posix().replace("'", "''")
            database.execute(f"""
                CREATE VIEW {table} AS SELECT * FROM read_csv(
                    '{file}', delim=';', header=true, auto_detect=false,
                    columns={columns!r}, dateformat='%Y-%m-%d', strict_mode=true
                )
            """)
        database.execute("""
            CREATE VIEW calendario AS
            SELECT data::DATE AS data, month(data)::INTEGER AS mes
            FROM generate_series(DATE '2026-01-01', DATE '2026-09-30', INTERVAL 1 DAY) AS dias(data)
        """)
    except BaseException:
        database.close()
        raise
    return database
