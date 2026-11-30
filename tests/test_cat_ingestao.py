"""Testes offline do manifesto e do cache de ingestão CAT."""

from __future__ import annotations

import hashlib
import io
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest import mock


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "cat" / "ingestao.py"
SPEC = importlib.util.spec_from_file_location("ingestao_cat", SCRIPT)
INGESTAO = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(INGESTAO)


class IngestaoCatTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="ingestao-cat-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inventario = self.root / "inventario.json"
        self.brutos = self.root / "data" / "brutos" / "cat"
        self.sources: dict[str, Path] = {}
        resources = []
        for month, count in (("2026-08", 1), ("2026-09", 2)):
            source = self.root / f"{month}.zip"
            self._write_zip(source, f"id;texto\n{month[-2:]};CAT\n")
            self.sources[month] = source
            source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            resources.append({
                "resource_id": f"00000000-0000-0000-0000-{count:012d}",
                "name_original": f"CAT {month}",
                "url": f"https://{INGESTAO.HOST_OFICIAL}/CAT.{month[-2:]}.ZIP",
                "competencia_nominal_mensal": month,
                "declared_size_bytes": None,
                "effective_size_bytes_from_http_range": source.stat().st_size,
                "sha256_observado": source_hash,
                "created": f"{month}-01T00:00:00",
                "metadata_modified": f"{month}-02T00:00:00",
                "availability_probe": {"head_last_modified": f"Mon, {month[-2:]} Sep 2026 00:00:00 GMT"},
            })
        self.inventario.write_text(json.dumps({
            "catalogos": [{"catalog_key": "inss-cat-atual", "resources": resources}]
        }), encoding="utf-8")

    @staticmethod
    def _write_zip(path: Path, text: str) -> None:
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("CAT.csv", text.encode("cp1252"))

    def ingest(self, competencies: list[str], **kwargs: object) -> list[dict]:
        return INGESTAO.ingestir(self.inventario, self.brutos, competencies, **kwargs)

    def test_importa_fontes_locais_preserva_bytes_e_rastreabilidade(self) -> None:
        result = self.ingest(["2026-09", "2026-08"], fontes_locais=self.sources)
        self.assertEqual([row["competencia"] for row in result], ["2026-08", "2026-09"])
        for item in result:
            stored = item["caminho"]
            self.assertIsInstance(stored, Path)
            self.assertEqual(stored.read_bytes(), self.sources[item["competencia"]].read_bytes())
            self.assertEqual(item["sha256"], hashlib.sha256(stored.read_bytes()).hexdigest())
            self.assertEqual(item["bytes"], stored.stat().st_size)
            self.assertTrue(item["recurso"])
            self.assertEqual(item["arquivo_original"], f"CAT.{item['competencia'][-2:]}.ZIP")
            self.assertEqual(item["metadados_fonte"]["sha256_perfil_historico"], item["sha256"])
            self.assertEqual(item["origem_ingestao"], "arquivo_local_fornecido")
            metadata = json.loads((stored.parent / f"{item['sha256']}.json").read_text(encoding="utf-8"))
            self.assertIsInstance(metadata["caminho"], str)

    def test_reexecucao_reutiliza_cache_sem_mudar_data_de_coleta(self) -> None:
        first = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})
        self.sources["2026-08"].write_bytes(b"arquivo local diferente que nao sera relido")
        second = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})
        self.assertEqual(first[0]["sha256"], second[0]["sha256"])
        self.assertEqual(first[0]["coleta_utc"], second[0]["coleta_utc"])
        self.assertEqual(first[0]["caminho"].read_bytes(), second[0]["caminho"].read_bytes())

    def test_atualizacao_preserva_versao_anterior(self) -> None:
        original = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})[0]
        changed = self.root / "republished.zip"
        self._write_zip(changed, "id;texto\n08;novo\n")
        payload = changed.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()

        def download(url: str, target: Path) -> tuple[int, str, str, str]:
            target.write_bytes(payload)
            return len(payload), digest, str(len(payload)), "Wed, 02 Sep 2026 00:00:00 GMT"

        with mock.patch.object(INGESTAO, "_download", side_effect=download):
            updated = self.ingest(["2026-08"], atualizar=True)[0]
        self.assertNotEqual(original["sha256"], updated["sha256"])
        self.assertTrue(original["caminho"].is_file())
        self.assertTrue(updated["caminho"].is_file())
        current = json.loads((updated["caminho"].parent / "atual.json").read_text(encoding="utf-8"))
        self.assertEqual(current["sha256"], updated["sha256"])

    def test_com_corrompido_e_rejeitado_sem_substituir_cache(self) -> None:
        original = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})[0]
        broken = self.root / "corrompido.zip"
        broken.write_bytes(b"PK\x03\x04 incompleto")
        with self.assertRaises(ValueError):
            self.ingest(["2026-08"], fontes_locais={"2026-08": broken}, atualizar=True)
        self.assertEqual(original["caminho"].read_bytes(), self.sources["2026-08"].read_bytes())
        self.assertFalse(list(original["caminho"].parent.glob("*.tmp")))

    def test_hash_local_diferente_do_perfil_e_rejeitado(self) -> None:
        changed = self.root / "versao-local-diferente.zip"
        self._write_zip(changed, "id;texto\n08;alterado\n")
        with self.assertRaisesRegex(ValueError, "Hash do arquivo local difere"):
            self.ingest(["2026-08"], fontes_locais={"2026-08": changed})
        self.assertEqual(list(self.brutos.rglob("*.zip")), [])

    def test_atualizacao_repara_cache_corrompido_com_mesmo_hash(self) -> None:
        original = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})[0]
        original["caminho"].write_bytes(b"corrupcao local")
        payload = self.sources["2026-08"].read_bytes()
        digest = hashlib.sha256(payload).hexdigest()

        def download(url: str, target: Path) -> tuple[int, str, str, str]:
            target.write_bytes(payload)
            return len(payload), digest, str(len(payload)), "Thu, 01 Sep 2026 00:00:00 GMT"

        with mock.patch.object(INGESTAO, "_download", side_effect=download):
            repaired = self.ingest(["2026-08"], atualizar=True)[0]
        metadata = json.loads((repaired["caminho"].parent / f"{digest}.json").read_text(encoding="utf-8"))
        self.assertEqual(repaired["sha256"], original["sha256"])
        self.assertEqual(repaired["coleta_utc"], original["coleta_utc"])
        self.assertTrue(metadata["cache_reparado"])
        self.assertEqual(repaired["caminho"].read_bytes(), payload)

    def test_detecta_alteracao_de_arquivo_em_cache(self) -> None:
        result = self.ingest(["2026-08"], fontes_locais={"2026-08": self.sources["2026-08"]})[0]
        result["caminho"].write_bytes(b"adulterado")
        with self.assertRaisesRegex(ValueError, "alterado ou incompleto"):
            self.ingest(["2026-08"])

    def test_somente_cache_nao_inicia_download(self) -> None:
        with self.assertRaises(FileNotFoundError):
            self.ingest(["2026-08"], somente_cache=True)
        self.assertEqual(list(self.brutos.rglob("*.zip")), [])

    def test_rejeita_urls_nao_oficiais_e_competencias_ausentes(self) -> None:
        catalog = json.loads(self.inventario.read_text(encoding="utf-8"))
        catalog["catalogos"][0]["resources"][0]["url"] = "https://example.com/cat.zip"
        self.inventario.write_text(json.dumps(catalog), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "URL fora"):
            self.ingest(["2026-08"])
        with self.assertRaisesRegex(ValueError, "ausente"):
            INGESTAO.ingestir(self.inventario, self.brutos, ["2026-07"])

    def test_download_persiste_versao_com_tamanho_http_conferido(self) -> None:
        payload = self.sources["2026-08"].read_bytes()
        target = self.root / "download.tmp"

        class Response:
            headers = {"Content-Length": str(len(payload)), "Last-Modified": "Thu, 01 Sep 2026 00:00:00 GMT"}
            status = 200

            def __init__(self) -> None:
                self.stream = io.BytesIO(payload)

            def __enter__(self) -> "Response":
                return self

            def __exit__(self, *args: object) -> None:
                self.stream.close()

            def geturl(self) -> str:
                return f"https://{INGESTAO.HOST_OFICIAL}/CAT.zip"

            def getcode(self) -> int:
                return self.status

            def read(self, size: int) -> bytes:
                return self.stream.read(size)

        class Opener:
            def open(self, *args: object, **kwargs: object) -> Response:
                return Response()

        with mock.patch.object(INGESTAO, "build_opener", return_value=Opener()):
            size, digest, length, last_modified = INGESTAO._download(
                f"https://{INGESTAO.HOST_OFICIAL}/CAT.zip", target
            )
        self.assertEqual(size, len(payload))
        self.assertEqual(digest, hashlib.sha256(payload).hexdigest())
        self.assertEqual(length, str(len(payload)))
        self.assertEqual(last_modified, Response.headers["Last-Modified"])

    def test_redirect_e_restrito_a_url_oficial_completa(self) -> None:
        class Response:
            pass

        request = INGESTAO.Request(f"https://{INGESTAO.HOST_OFICIAL}/origem.zip")
        for url in (
            "http://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/arquivo.zip",
            "https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com.evil.test/arquivo.zip",
            "https://usuario@armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/arquivo.zip",
        ):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "Redirecionamento"):
                INGESTAO.RedirectOfficialOnly().redirect_request(
                    request, Response(), 302, "Found", {}, url
                )

    def test_download_rejeita_status_diferente_de_200(self) -> None:
        class Response:
            status = 206
            headers: dict[str, str] = {}

            def __enter__(self) -> "Response":
                return self

            def __exit__(self, *args: object) -> None:
                pass

            def geturl(self) -> str:
                return f"https://{INGESTAO.HOST_OFICIAL}/CAT.zip"

        class Opener:
            def open(self, *args: object, **kwargs: object) -> Response:
                return Response()

        target = self.root / "partial.tmp"
        with mock.patch.object(INGESTAO, "build_opener", return_value=Opener()):
            with self.assertRaisesRegex(ValueError, "HTTP 206"):
                INGESTAO._download(f"https://{INGESTAO.HOST_OFICIAL}/CAT.zip", target)


if __name__ == "__main__":
    unittest.main()
