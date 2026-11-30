"""Cenários reproduzíveis e preservação de multiplicidades com dados fictícios."""

from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from scripts.cat import cenarios_2026 as comparador


class Cenarios2026Tests(unittest.TestCase):
    def test_precedencia_pelo_mes_e_fallback_reproduzivel(self):
        maio, junho, julho = "2026-05", "2026-06", "2026-07"
        referencia = {julho: {"2026-07-01": 2, "2026-10-01": 1},
                      junho: {"2026-07-01": 1, "2026-10-01": 1},
                      maio: {"2026-07-01": 10, "2026-04-30": 1}}
        self.assertEqual(comparador.fonte_por_dia(referencia), {"2026-04-30": maio, "2026-07-01": julho, "2026-10-01": julho})
        self.assertEqual(comparador.fonte_por_dia(dict(reversed(list(referencia.items())))),
                         comparador.fonte_por_dia(referencia))

    def test_contencao_exige_multiplicidade_e_nao_apenas_presenca(self):
        dados = {"menor": Counter({b"x": 3}), "maior": Counter({b"x": 2, b"y": 4})}
        contencao = comparador.verificar_inclusao(dados, [("menor", "maior")])[0]
        self.assertEqual(contencao["fingerprints_compartilhados"], 1)
        self.assertEqual(contencao["menor_multiplicidade_somada"], 2)
        self.assertEqual(contencao["registros_sem_cobertura_no_abrangente"], 1)

    def test_saida_recusa_manifesto_brutos_e_local_desconhecido(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp).resolve()
            (raiz / "data/qualidade/cat").mkdir(parents=True)
            permitida = raiz / "data/qualidade/cat/simulacao-cenarios-2026.json"
            self.assertEqual(comparador.validar_saida(permitida, raiz), permitida)
            for nome in ("data/qualidade/cat/manifesto.json", "data/brutos/cat/origem.zip", "outro.json"):
                with self.subTest(nome=nome), self.assertRaisesRegex(ValueError, "saída"):
                    comparador.validar_saida(raiz / nome, raiz)
            permitida.mkdir()
            with self.assertRaisesRegex(ValueError, "regulares"):
                comparador.validar_saida(permitida, raiz)

    def test_scenarios_reconciliam_e_mostram_perda_por_precedencia(self):
        meses = tuple(f"2026-{mes:02d}" for mes in range(4, 8))
        base = {campo: "" for campo in comparador.COLUNAS_PROJECAO}
        base.update(tipo_acidente_original="Típico", status_mapeamento_anatomico="regiao_ampla",
                    grupo_anatomico="Maos", regiao_visualizavel="sim", sexo_original="Masculino")

        def linha(chave, emissao, ocorrencia="2026-04-01"):
            return chave, {**base, "data_emissao_cat": emissao, "data_acidente": ocorrencia}

        jun = linha(b"j", "2026-06-01")
        jul = linha(b"l", "2026-07-01")
        particoes = dict(zip(meses, [[linha(b"extra", "2026-05-01"), linha(b"a", "2026-04-01")],
                                     [linha(b"m", "2026-05-01", "2025-12-30"), jun, jun, jul],
                                     [jun, jun, jul], [jul]], strict=True))
        entradas = []
        auditadas = {}
        for mes, linhas in particoes.items():
            entradas.append({"competencia": mes, "recurso": f"id-{mes}", "sha256": f"bruto-{mes}",
                             "processados": len(linhas), "status": "processado", "saida": {"sha256": f"tratado-{mes}"}})
            auditadas[mes] = {"recurso_id": f"id-{mes}", "sha256_bruto": f"bruto-{mes}",
                              "sha256_tratado": f"tratado-{mes}", "temporal": {"emissoes_por_dia":
                              dict(Counter(l["data_emissao_cat"] for _, l in linhas))}}
        manifesto = {"recursos": entradas, "assinatura": {"contrato": "c", "versao_regras": "1"}}
        area = SimpleNamespace(manifesto=Path("ativo.json"))
        with (patch.object(comparador, "COMPETENCIAS", meses), patch.object(comparador, "ler_json", return_value=manifesto),
              patch.object(comparador, "validar", return_value={"processados": 10}),
              patch.object(comparador, "linhas_da_fonte", side_effect=lambda a, e: particoes[e["competencia"]])):
            resultado = comparador.simular(area, {"arquivos": auditadas})
            self.assertEqual(resultado, comparador.simular(area, {"arquivos": auditadas}))
        a, b, c = (resultado["cenarios"][nome] for nome in "ABC")
        self.assertEqual([x["registros"] for x in (a, b, c)], [10, 6, 5])
        self.assertEqual(b["repeticoes"]["excedentes_internos"], 1)
        self.assertEqual(b["repeticoes"]["fingerprints_ausentes_frente_ao_integral"], 0)
        self.assertEqual(c["repeticoes"]["fingerprints_ausentes_frente_ao_integral"], 1)
        self.assertEqual(c["repeticoes"]["multiplicidade_deficit_frente_ao_maximo_por_recurso"], 1)
        self.assertEqual([x["ocorrencias_antes_de_2026"] for x in (a, b, c)], [1, 1, 1])
        self.assertEqual(resultado["recursos"]["2026-06"]["recurso_id"], "id-2026-06")
        self.assertTrue(resultado["sequencia_fora_do_mes"][0]["igual"])

        manifesto["recursos"][0]["saida"]["sha256"] = "outro-hash"
        with patch.object(comparador, "COMPETENCIAS", meses):
            with self.assertRaisesRegex(ValueError, "hashes divergem"):
                comparador.validar_referencia(entradas, {"arquivos": auditadas})
