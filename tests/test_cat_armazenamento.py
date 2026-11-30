import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from datetime import datetime, timezone, timedelta
import unittest
from unittest.mock import patch

from scripts.cat.armazenamento import AuditoriaSeguraError, auditar


def _projeto(tmp_path):
    raiz = tmp_path / "projeto"
    raiz.mkdir()
    subprocess.run(["git", "init", str(raiz)], check=True, capture_output=True)
    for caminho in (
        "data/brutos/cat", "data/tratados/cat/ativa", "data/tratados/cat/anterior",
        "data/temporarios/cat", "data/qualidade/cat", "powerbi", "docs",
    ):
        (raiz / caminho).mkdir(parents=True, exist_ok=True)
    (raiz / "data/qualidade/cat/pipeline.lock").touch()
    (raiz / "data/brutos/cat/fonte.zip").write_bytes(b"bruto")
    (raiz / "data/tratados/cat/ativa/CAT-2026-01.csv").write_bytes(b"ativo")
    (raiz / "data/tratados/cat/anterior/CAT-2026-01.csv").write_bytes(b"antigo")
    manifesto = {
        "diretorio_csv": "tratados/cat/ativa",
        "recursos": [{"status": "processado", "saida": {
            "caminho": "tratados/cat/ativa/CAT-2026-01.csv", "sha256": hashlib.sha256(b"ativo").hexdigest()}}],
    }
    (raiz / "data/qualidade/cat/manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
    (raiz / "data/qualidade/cat/qualidade-anterior.json").write_text("{}", encoding="utf-8")
    return raiz


class ArmazenamentoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.raiz = _projeto(Path(self.temp.name))

    def test_audita_protege_bruto_ativo_e_publicacao_antiga_sem_manifesto(self):
        resultado = auditar(self.raiz, agora=datetime.now(timezone.utc))
        self.assertEqual(resultado["categorias_data"]["brutos"]["bytes_logicos"], 5)
        self.assertEqual(resultado["categorias_data"]["publicacao_ativa"]["bytes_logicos"], 5)
        self.assertEqual(resultado["categorias_data"]["publicacoes_anteriores"]["bytes_logicos"], 6)
        self.assertEqual(resultado["candidatos_condicionais"], [])
        self.assertFalse(resultado["publicacoes_anteriores"][0]["manifesto_independente"])

    def test_aponta_cache_antigo_em_pares_sem_excluir(self):
        pasta = self.raiz / "data/temporarios/cat"
        csv_cache, json_cache = pasta / ("a" * 64 + ".csv"), pasta / ("a" * 64 + ".json")
        csv_cache.write_bytes(b"ativo")
        json_cache.write_text(json.dumps({"csv_sha256": hashlib.sha256(b"ativo").hexdigest(),
                                                                          "qualidade": {}, "fingerprints": {}}), encoding="utf-8")
        antigo = datetime.now().timestamp() - 48 * 3600
        os.utime(csv_cache, (antigo, antigo))
        os.utime(json_cache, (antigo, antigo))

        resultado = auditar(self.raiz, agora=datetime.now(timezone.utc))

        candidatos = resultado["candidatos_condicionais"]
        self.assertEqual(len(candidatos), 1)
        self.assertEqual(resultado["economia_maxima_condicional_bytes"], csv_cache.stat().st_size + json_cache.stat().st_size)
        self.assertTrue(all(item["exclusao_executada"] is False for item in candidatos))
        self.assertTrue(csv_cache.exists() and json_cache.exists())

    def test_copia_identica_exige_anterior_validada_e_protege_rastreados(self):
        copia = self.raiz / ("data/tratados/cat/" + "a" * 32)
        copia.mkdir()
        csv_copia = copia / "CAT-2026-01.csv"
        csv_copia.write_bytes(b"ativo")
        (self.raiz / ("data/qualidade/cat/qualidade-" + "a" * 32 + ".json")).write_text("{}", encoding="utf-8")
        self.assertEqual(auditar(self.raiz)["candidatos_condicionais"], [])
        with patch("scripts.cat.armazenamento._manifesto_incremental_referenciado",
                              return_value={"status": "válido segundo scripts.cat.pipeline.validar", "id_publicacao": "anterior"}):
                self.assertEqual(len(auditar(self.raiz)["candidatos_condicionais"]), 1)
                subprocess.run(["git", "-C", str(self.raiz), "add", str(csv_copia)], check=True, capture_output=True)
                self.assertEqual(auditar(self.raiz)["candidatos_condicionais"], [])
        self.assertEqual(csv_copia.read_bytes(), b"ativo")

    def test_recusa_sha_divergente_da_publicacao_ativa(self):
        (self.raiz / "data/tratados/cat/ativa/CAT-2026-01.csv").write_bytes(b"outro")
        with self.assertRaisesRegex(AuditoriaSeguraError, "SHA-256"):
                auditar(self.raiz)

    def test_falha_se_lock_ou_manifesto_nao_existem(self):
        lock = self.raiz / "data/qualidade/cat/pipeline.lock"
        manifesto = self.raiz / "data/qualidade/cat/manifesto.json"
        lock.unlink()
        with self.assertRaisesRegex(AuditoriaSeguraError, "Lock persistente"):
                auditar(self.raiz)
        lock.touch()
        manifesto.unlink()
        with self.assertRaisesRegex(AuditoriaSeguraError, "Manifesto CAT ativo"):
                auditar(self.raiz)

    def test_recusa_reparse_point_quando_sistema_permite_symlink(self):
        link = self.raiz / "data/tratados/cat/link-externo"
        fora = Path(self.temp.name) / "fora"
        fora.mkdir()
        try:
                link.symlink_to(fora, target_is_directory=True)
        except (OSError, NotImplementedError):
                self.skipTest("O sistema de arquivos não permite criar symlink neste ambiente.")
        with self.assertRaisesRegex(AuditoriaSeguraError, "Links simbólicos"):
                auditar(self.raiz)


if __name__ == "__main__":
    unittest.main()
