"""Testes sintéticos de agregação e proteção demográfica."""

import unittest

from scripts.cat.auditoria_campos import AuditoriaCampos


def linha(**sobrescritas):
    origem = ["valor de teste"] * 27
    origem[1] = "2026/08"
    origem[2] = "012345"
    origem[3] = "ocupação publicada"
    origem[4] = "-"
    origem[5] = "-"
    origem[6] = "0000"
    origem[7] = "atividade publicada"
    origem[11] = "Sim"
    origem[15] = "Braço entre o punho e o ombro"
    origem[16] = "Masculino"
    origem[17] = "Típico"
    origem[18] = "São Paulo"
    origem[19] = "São Paulo"
    origem[22] = "10/08/2026"
    origem[23] = "1980/01"
    origem[24] = "20/08/2026"
    origem[25] = "Cnpj/Cgc"
    for chave, valor in sobrescritas.items():
        origem[int(chave) - 1] = valor
    tratada = {
        "faixa_etaria_na_ocorrencia": "40–49",
        "tipo_acidente_original": "Típico",
        "data_emissao_cat": "2026-08-20",
        "data_acidente": "2026-08-10",
    }
    return origem, tratada


class AuditoriaCamposTests(unittest.TestCase):
    def test_classifica_estados_sem_exportar_valores_de_origem(self):
        auditoria = AuditoriaCampos("2026-08", minimo_celula=2)
        valido, tratada = linha()
        auditoria.observar(valido, tratada)
        vazio, tratada_vazia = linha(**{"1": ""})
        auditoria.observar(vazio, tratada_vazia)
        resultado = auditoria.resultado()

        self.assertEqual(sum(item["registros"] for item in
                             resultado["campos"]["agente_causador"]["estados"].values()), 2)
        self.assertEqual(resultado["campos"]["agente_causador"]["estados"]["suprimido_por_privacidade"]
                         ["registros"], 2)
        self.assertEqual(resultado["campos"]["cnae_codigo"]["estados"]["marcador_ausencia"]["registros"], 2)
        self.assertEqual(resultado["campos"]["sexo"]["estados"]["preenchido_valido"]["registros"], 2)
        self.assertEqual(resultado["campos"]["origem_cadastramento"]["preenchidos"], 2)
        self.assertEqual(resultado["campos"]["faixa_etaria_na_ocorrencia"]["preenchidos"], 2)
        self.assertNotIn("CNPJ", str(resultado))
        self.assertNotIn("1980", str(resultado))
        self.assertNotIn("Braço entre", str(resultado))

    def test_campos_ausentes_do_leiaute_sao_inexistentes(self):
        auditoria = AuditoriaCampos("2026-08", minimo_celula=1)
        auditoria.observar(*linha())
        campos = auditoria.resultado()["campos"]
        for nome in ("codigo_parte_corpo", "lateralidade"):
            self.assertEqual(campos[nome]["estados"], {
                "inexistente": {"registros": 1, "percentual": 100.0}
            })

    def test_diferencia_ausencia_marcador_invalidez_e_categoria_desconhecida(self):
        auditoria = AuditoriaCampos("2026-08", minimo_celula=1)
        entradas = [
            linha(**{"17": "Masculino", "24": "1980/01", "18": "Típico", "3": "012345"}),
            linha(**{"17": "Não Informado", "24": "", "18": "Típico", "3": "012345"}),
            linha(**{"17": "Masculino", "24": "31/02/1980", "18": "novo tipo", "3": "123"}),
        ]
        for origem, tratada in entradas:
            auditoria.observar(origem, tratada)
        resultado = auditoria.resultado()

        estados_sexo = resultado["campos"]["sexo"]["estados"]
        self.assertEqual(estados_sexo["preenchido_valido"]["registros"], 2)
        self.assertEqual(estados_sexo["marcador_ausencia"]["registros"], 1)
        estados_nascimento = resultado["campos"]["data_nascimento"]["estados"]
        self.assertEqual(estados_nascimento["preenchido_valido"]["registros"], 1)
        self.assertEqual(estados_nascimento["vazio"]["registros"], 1)
        self.assertEqual(estados_nascimento["invalido"]["registros"], 1)
        self.assertEqual(resultado["campos"]["tipo_acidente"]["estados"]["desconhecido"]["registros"], 1)
        self.assertEqual(resultado["campos"]["cbo_codigo"]["estados"]["invalido"]["registros"], 1)

    def test_suprime_celulas_raras_e_nao_publica_dados_brutos_nem_dob(self):
        auditoria = AuditoriaCampos("2026-08", minimo_celula=3)
        for _ in range(2):
            auditoria.observar(*linha(**{"17": "Masculino", "24": "1980/01"}))
        auditoria.observar(*linha(**{"17": "Feminino", "24": "1975/12"}))
        resultado = auditoria.resultado()

        sexo = resultado["campos"]["sexo"]["estados"]
        self.assertEqual(sexo, {"preenchido_valido": {"registros": 3, "percentual": 100.0}})
        texto = str(resultado)
        self.assertNotIn("1980", texto)
        self.assertNotIn("1975", texto)
        self.assertNotIn("chave_linha", texto)
        self.assertNotIn("São Paulo", texto)
        self.assertTrue(resultado["privacidade"]["valores_de_data_nascimento_lidos_somente_em_memoria"])
        self.assertEqual(resultado["privacidade"]["uf_ocorrencia"], "bloqueada_para_analise_geografica")

    def test_relaciona_campos_demograficos_com_mes_e_tipo_sem_celulas_raras(self):
        auditoria = AuditoriaCampos("2026-08", minimo_celula=2)
        for _ in range(3):
            auditoria.observar(*linha(**{"17": "Não Informado", "24": "", "18": "Típico"}))
        for _ in range(2):
            origem, tratada = linha(**{"17": "Feminino", "24": "1980/01", "18": "Trajeto"})
            tratada["tipo_acidente_original"] = "Trajeto"
            auditoria.observar(origem, tratada)
        resultado = auditoria.resultado()
        conjunta = resultado["associacoes_demograficas"]["demografia_conjunta"]
        self.assertEqual(conjunta["categorias"]["ambos_sem_dado_util"]["registros"], 3)
        self.assertEqual(conjunta["categorias"]["nascimento_sem_data_diaria"]["registros"], 2)
        por_tipo = resultado["associacoes_demograficas"]["demografia_por_tipo"]
        self.assertEqual(por_tipo["tipico"]["grupos"]["ambos_sem_dado_util"]["registros"], 3)
        self.assertEqual(por_tipo["trajeto"]["grupos"]["nascimento_sem_data_diaria"]["registros"], 2)
        self.assertNotIn("1980", str(resultado))

    def test_rejeita_linha_de_largura_incompativel(self):
        auditoria = AuditoriaCampos("2026-08")
        with self.assertRaisesRegex(ValueError, "27 colunas"):
            auditoria.observar(["valor"], {})
        self.assertEqual(auditoria.resultado()["registros_observados"], 0)


if __name__ == "__main__":
    unittest.main()
