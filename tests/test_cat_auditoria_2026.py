"""Testa reconciliação e supressão dos agregados documentais."""

from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.cat import auditoria_2026 as auditoria


class Auditoria2026Tests(unittest.TestCase):
    def test_compara_matriz_por_competencia_apesar_da_ordem(self):
        meses = ("2026-01", "2026-02", "2026-03", "2026-04")
        recursos = [{"competencia": mes, "status": "processado"} for mes in meses]
        estado = {"recursos": recursos, "assinatura": {"contrato": "teste", "versao_regras": "teste"},
                  "relatorio": {"caminho": "relatorio.json"}}
        relatorio = {"arquivos": {mes: {"avisos": {}} for mes in meses}, "sobreposicoes": []}
        for j, direita in enumerate(meses):
            for esquerda in meses[:j]:
                relatorio["sobreposicoes"].append({"competencias": [esquerda, direita],
                                                   "linhas_distintas_iguais": 1, "menor_multiplicidade_somada": 1})

        def particao(area, entrada, anatomia, datas, meses_cache):
            datas[b"digest"] = ("2026-01", "2026-01")
            return {}, {b"digest": 1}

        area = SimpleNamespace(manifesto=Path("manifesto.json"), dados=Path("."))
        with (patch.object(auditoria, "COMPETENCIAS", meses),
              patch.object(auditoria, "ler_json", side_effect=[estado, relatorio]),
              patch.object(auditoria, "validar", return_value={"repeticoes_internas_excedentes": 0}),
              patch.object(auditoria, "auditar_particao", side_effect=particao)):
            self.assertEqual(len(auditoria.auditar(area)["repeticoes"]["pares"]), 6)

    def test_omite_estratos_combinados_raros_sem_perder_totais_marginais(self):
        raro = {"tipo_acidente": "doenca", "status": "regiao_ampla", "elegibilidade": "elegivel",
                "grupo": "Cabeca", "registros": 1}
        comum = {**raro, "grupo": "Dorso", "registros": 100}
        bloco = {"tipo_status_elegibilidade_e_grupo": [raro, comum], "status_elegibilidade_e_grupo": [raro, comum]}
        relatorio = {"arquivos": {"2026-01": {"temporal": {"intervalos_dias": {10: 1}}}},
                     "repeticoes": {"pares": [{"fingerprints_por_mes_de_ocorrencia": {"2026-01": 1},
                                               "fingerprints_por_mes_de_emissao": {"2026-02": 14}}],
                                    "distribuicao_temporal_na_janela": {}},
                     "anatomia": {"janela": bloco, "competencias": {}}}
        publico = auditoria.publicavel(relatorio)
        resultado = publico["anatomia"]["janela"]
        self.assertEqual(resultado["tipo_status_elegibilidade_e_grupo"], [])
        self.assertEqual(resultado["resumo_por_tipo"]["doenca"]["elegiveis"], 101)
        self.assertEqual(resultado["resumo_por_tipo"]["doenca"]["regioes"]["publicados"], {})
        self.assertIsNone(publico["repeticoes"]["pares"][0]["fingerprints_por_mes_de_ocorrencia"])
        self.assertNotIn("intervalos_dias", publico["arquivos"]["2026-01"]["temporal"])
        self.assertEqual(len(relatorio["anatomia"]["janela"]["tipo_status_elegibilidade_e_grupo"]), 2)
