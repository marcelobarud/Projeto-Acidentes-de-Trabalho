"""Testes da publicação e da reconciliação, sem acesso à rede."""

from collections import Counter
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.cat import pipeline


class PipelineTests(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.area = pipeline.Area(Path(pasta.name))
        self.primeiro = self.origem("2026-08", b"primeiro")
        self.segundo = self.origem("2026-09", b"segundo")
        self.referencia = self.area.dados / "referencia.json"
        pipeline.gravar_json(self.referencia, {"perfis": [
            {"resource_id": o["recurso"], "sha256": o["sha256"], "linhas": 3}
            for o in (self.primeiro, self.segundo)]})
        self.origens = {o["competencia"]: o for o in (self.primeiro, self.segundo)}

        def simular_ingestao(inventario, brutos, competencias, **opcoes):
            return [self.origens[mes].copy() for mes in reversed(competencias)]

        self.ingestao = self.enterContext(patch.object(pipeline, "ingestir", side_effect=simular_ingestao))
        self.transformar = self.enterContext(patch.object(pipeline, "processar", side_effect=self.particao))

    def origem(self, competencia, conteudo):
        sha = hashlib.sha256(conteudo).hexdigest()
        arquivo = self.area.brutos / f"{competencia}-{sha}.zip"
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_bytes(conteudo)
        return {"catalogo": "sintetico", "recurso": f"recurso-{competencia}", "nome": arquivo.name,
                "coleta_utc": "2026-11-29T12:00:00+00:00", "competencia": competencia,
                "url": "https://inss.gov.br/fixture.zip", "bytes": len(conteudo), "sha256": sha, "caminho": arquivo}

    def particao(self, origem, destino):
        with destino.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(pipeline.CAMPOS_SAIDA)
            writer.writerows([[origem["competencia"]] * len(pipeline.CAMPOS_SAIDA)] * 3)
        qualidade = {"lidos": 3, "processados": 3, "nao_processados": 0, "anatomia_visualizavel": 2,
                     "datas": {"distribuicao_ocorrencia_por_mes": {origem["competencia"]: 3}}}
        return qualidade, Counter({b"linha-a": 2, b"linha-b": 1})

    def executar(self, *meses, **opcoes):
        return pipeline.executar(self.area, Path("inventario.json"), self.referencia, meses, **opcoes)

    def test_incremental_e_idempotente_em_ordem_diferente(self):
        _, inicial, _ = self.executar("2026-08")
        _, ampliado, totais = self.executar("2026-09", "2026-08")
        self.assertEqual(self.transformar.call_count, 2)
        self.assertEqual(totais["processados"], 6)
        self.assertEqual(totais["repeticoes_internas_excedentes"], 2)
        self.assertEqual(ampliado["recursos"][0]["modo_processamento"], "reaproveitado")
        self.assertNotEqual(inicial["diretorio_csv"], ampliado["diretorio_csv"])
        relatorio = pipeline.ler_json(self.area.dados / ampliado["relatorio"]["caminho"])
        self.assertEqual(relatorio["sobreposicoes"][0]["linhas_distintas_iguais"], 2)
        self.assertEqual(relatorio["indicadores_janela"]["anatomia_visualizavel"], 4)
        self.assertEqual(relatorio["indicadores_janela"]["datas"]["distribuicao_ocorrencia_por_mes"],
                         {"2026-08": 3, "2026-09": 3})
        status, repetido, _ = self.executar("2026-08", "2026-09")
        self.assertEqual(status, "reaproveitado")
        self.assertEqual(repetido, ampliado)
        self.assertEqual(self.transformar.call_count, 2)

    def test_pula_bruto_identico_e_preserva_associacao(self):
        self.origens["2026-09"] = self.origem("2026-09", b"primeiro")
        _, manifesto, totais = self.executar("2026-09", "2026-08")
        self.assertEqual(totais["processados"], 3)
        self.assertEqual(totais["arquivos_brutos_identicos"], 1)
        self.assertEqual(manifesto["recursos"][1]["alias_de"], self.primeiro["recurso"])
        self.assertEqual(self.transformar.call_count, 1)

    def test_republicacao_seleciona_uma_versao_e_preserva_bruto_anterior(self):
        self.executar("2026-08")
        novo = self.origem("2026-08", b"republicado")
        self.origens["2026-08"] = novo
        _, manifesto, totais = self.executar("2026-08", atualizar=True)
        self.assertEqual(totais["processados"], 3)
        self.assertEqual(manifesto["status_referencia"], "versao_divergente_requer_revisao")
        self.assertEqual(manifesto["recursos"][0]["substitui_sha256"], self.primeiro["sha256"])
        self.assertTrue(self.primeiro["caminho"].is_file())

    def test_falha_mantem_manifesto_ativo_e_permite_recuperacao(self):
        self.executar("2026-08")
        anterior = self.area.manifesto.read_bytes()
        with patch.object(pipeline, "processar", side_effect=ValueError("Layout bloqueado no cabeçalho.")):
            with self.assertRaisesRegex(ValueError, "Layout bloqueado"):
                self.executar("2026-08", "2026-09")
        self.assertEqual(anterior, self.area.manifesto.read_bytes())
        self.assertTrue((self.area.qualidade / "ultima-falha.json").is_file())
        _, _, totais = self.executar("2026-08", "2026-09", forcar=True)
        self.assertEqual(totais["processados"], 6)
        self.assertFalse((self.area.qualidade / "ultima-falha.json").exists())

    def test_interrupcao_preserva_publicacao_e_permite_retomar(self):
        self.executar("2026-08")
        anterior = self.area.manifesto.read_bytes()
        with patch.object(pipeline, "processar", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.executar("2026-08", "2026-09")
        self.assertEqual(self.area.manifesto.read_bytes(), anterior)
        self.assertEqual(self.executar(acao="validar")[2]["processados"], 3)
        self.assertEqual(self.executar("2026-08", "2026-09")[2]["processados"], 6)

    def test_validacao_detecta_csv_modificado_e_reexecucao_recupera(self):
        _, anterior, _ = self.executar("2026-08")
        entrada = anterior["recursos"][0]
        (self.area.dados / entrada["saida"]["caminho"]).write_bytes(b"arquivo parcial")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.executar(acao="validar")
        _, recuperado, _ = self.executar("2026-08")
        self.assertEqual(entrada["saida"]["sha256"], recuperado["recursos"][0]["saida"]["sha256"])
        self.assertNotEqual(anterior["diretorio_csv"], recuperado["diretorio_csv"])
        self.assertEqual(self.transformar.call_count, 1)

    def test_processar_exige_cache_e_ingerir_grava_metadados(self):
        self.executar("2026-08", acao="ingerir")
        self.assertTrue((self.area.qualidade / "ingestao.json").is_file())
        self.assertFalse(self.area.manifesto.exists())
        self.executar("2026-08", acao="processar")
        self.assertTrue(self.ingestao.call_args.kwargs["somente_cache"])
