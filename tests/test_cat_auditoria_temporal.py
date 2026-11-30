"""Conciliação das matrizes de datas e repetições publicáveis."""

from collections import Counter
import unittest

from scripts.cat.auditoria_temporal import AuditoriaTemporal, sobreposicoes


class AuditoriaTemporalTests(unittest.TestCase):
    def test_precisao_datas_e_intervalo_preservados(self):
        auditoria = AuditoriaTemporal("2026-02")
        casos = [
            ("2026-01-31", "2026-02-01", "valida", "valida"),
            ("2026-03-01", "2026-02-28", "valida", "valida"),
            ("2026-02", "2026-02-04", "valida_mes", "valida"),
            ("", "", "invalida", "ausente"),
        ]
        for ocorrencia, emissao, estado_ocorrencia, estado_emissao in casos:
            auditoria.observar({"data_acidente": ocorrencia, "data_emissao_cat": emissao,
                               "status_data_ocorrencia": estado_ocorrencia, "status_data_emissao": estado_emissao})
        relatorio = auditoria.resultado()
        self.assertEqual(relatorio["ocorrencias_por_mes"], {"2026-01": 1, "2026-02": 1, "2026-03": 1})
        self.assertEqual(relatorio["ocorrencias_posteriores_ao_mes_nominal"], 1)
        self.assertEqual(relatorio["ocorrencias_anteriores_ao_mes_nominal"], 1)
        self.assertEqual(relatorio["ocorrencia_minimo_mes"], "2026-02")
        self.assertEqual(relatorio["emissoes_antes_do_acidente"], 1)
        self.assertEqual(relatorio["emissoes_depois_do_acidente"], 1)
        self.assertEqual(relatorio["intervalos_dias"], {-1: 1, 1: 1})
        self.assertEqual(relatorio["estados_datas"]["emissao"]["ausente"], 1)

    def test_sobreposicao_global_nao_soma_pares_e_distingue_multiplicidades(self):
        particoes = {"a": Counter({b"x": 2, b"y": 2}), "b": Counter({b"x": 3}), "c": Counter({b"x": 1})}
        datas = {b"x": ("2026-01", "2026-02"), b"y": ("2026-01", "2026-01")}
        relatorio = sobreposicoes(particoes, datas)
        self.assertEqual(relatorio["internas"]["a"], {"fingerprints_repetidos": 2, "linhas_envolvidas": 4, "excedentes": 2})
        self.assertEqual(relatorio["pares"][0]["linhas_envolvidas"], 5)
        self.assertEqual(relatorio["pares"][0]["menor_multiplicidade_somada"], 2)
        self.assertEqual(relatorio["entre_competencias"], {"fingerprints_compartilhados": 1, "linhas_envolvidas": 6, "excedentes": 5})
        self.assertEqual(relatorio["janela"], {"fingerprints_repetidos": 2, "linhas_envolvidas": 8, "excedentes": 6})
        self.assertEqual(relatorio["excedentes_de_presenca_entre_competencias"], 2)
        self.assertEqual(relatorio["distribuicao_temporal_na_janela"]["emissao"]["2026-02"]["excedentes"], 5)
