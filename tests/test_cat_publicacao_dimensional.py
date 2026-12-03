import csv
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
import zipfile

from scripts.cat.pipeline import digest, gravar_json
from scripts.cat import publicacao_dimensional as dimensional
from scripts.cat.publicacao_analitica import CAMPOS_ANALITICOS, POLITICA


class PublicacaoDimensionalTest(unittest.TestCase):
    def setUp(self):
        area = self.enterContext(TemporaryDirectory())
        self.raiz = Path(area)
        self.plana = self.raiz / "data/analitica/cat"
        self.snapshot = self.plana / "snapshot-plano"
        self.snapshot.mkdir(parents=True)
        self.base = self.raiz / "data/analitica/cat-dimensional"
        self.arquivo = self.snapshot / "CAT-2026-01.csv"
        self.enterContext(patch.object(dimensional, "validar_publicacao"))
        self.registro = {
            **dict.fromkeys(CAMPOS_ANALITICOS, ""),
            "recurso_id": "fixture", "competencia_nominal": "2026-01",
            "data_acidente": "2026-01-01", "data_emissao_cat": "2026-01-02",
            "cbo_codigo": "000000", "parte_corpo_original": "Mão", "grupo_anatomico": "Maos",
            "status_mapeamento_anatomico": "exato", "regiao_visualizavel": "sim",
        }
        self.gravar_fonte()

    def gravar_fonte(self, *, identidade="origem", linhas=None):
        linhas = linhas or [self.registro, self.registro, {
            **self.registro, "regiao_visualizavel": "nao", "cbo_codigo": "",
            "status_mapeamento_anatomico": "ausente", "data_acidente": "2026-10-01",
        }]
        with self.arquivo.open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.DictWriter(stream, fieldnames=CAMPOS_ANALITICOS, delimiter=";")
            escritor.writeheader()
            for i, linha in enumerate(linhas, 1):
                escritor.writerow({**linha, "posicao_linha_origem": i})
        visual = sum(linha["regiao_visualizavel"] == "sim" for linha in linhas)
        gravar_json(self.plana / "manifesto.json", {
            "politica": POLITICA, "diretorio_csv": self.snapshot.name, "versao_regras_origem": "fixture",
            "identidade_publicacao": identidade, "registros": len(linhas),
            "elegiveis_silhueta": visual, "fora_da_silhueta": len(linhas) - visual,
            "recursos": [{"competencia_nominal": "2026-01", "recurso_id": "fixture", "registros": len(linhas)}],
            "arquivos": [{"nome": self.arquivo.name, "registros": len(linhas), "sha256": digest(self.arquivo)}],
        })

    def csv(self, pasta, tabela):
        with (pasta / f"{tabela}.csv").open(encoding="utf-8", newline="") as stream:
            leitor = csv.DictReader(stream, delimiter=";")
            self.assertEqual(leitor.fieldnames, list(dimensional.SCHEMAS[tabela]))
            return list(leitor)

    def test_materializa_multiplicidade_chaves_e_desconhecidos(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        fato = self.csv(pasta, "FatoCAT")
        self.assertEqual(len(fato), 3)
        self.assertEqual(fato[0], fato[1])
        self.assertEqual({l["Chave"] for l in self.csv(pasta, "DimCBO")}, {"000000", dimensional.AUSENTE})
        self.assertEqual(self.csv(pasta, "DimCNAE")[0]["SituacaoCodigo"], "Ausente")
        self.assertEqual(fato[0]["chave_anatomica"], str(dimensional._registro_anatomia(self.registro)[0]))
        self.assertEqual(manifesto["limites_temporais"]["data_acidente"], ["2026-01-01", "2026-10-01"])
        self.assertEqual(manifesto["integridade"], {"chaves_orfas": 0, "chaves_duplicadas": 0})
        self.assertEqual(manifesto["elegiveis_silhueta"], 2)
        self.assertEqual(dimensional.publicar(self.raiz), (pasta, manifesto))
        self.assertEqual((pasta / "manifesto.json").read_bytes(), (self.base / "manifesto.json").read_bytes())

    def test_chaves_estaveis_e_ponteiro_publicado_depois_do_snapshot(self):
        anterior, _ = dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        bytes_anteriores = ponteiro.read_bytes()
        antiga_chave = self.csv(anterior, "FatoCAT")[0]["chave_anatomica"]
        self.gravar_fonte(identidade="nova", linhas=[self.registro, {**self.registro, "cbo_codigo": "012345"}])

        def falhar_ponteiro(caminho, dados):
            if caminho == ponteiro:
                raise OSError("Falha simulada antes de ativar o snapshot")
            gravar_json(caminho, dados)

        with patch.object(dimensional, "gravar_json", side_effect=falhar_ponteiro):
            with self.assertRaises(OSError):
                dimensional.publicar(self.raiz)
        self.assertEqual(ponteiro.read_bytes(), bytes_anteriores)
        novo, manifesto = dimensional.publicar(self.raiz)
        self.assertNotEqual(novo, anterior)
        self.assertTrue(anterior.exists())
        self.assertEqual(json.loads(ponteiro.read_bytes())["snapshot"], novo.name)
        self.assertEqual(self.csv(novo, "FatoCAT")[0]["chave_anatomica"], antiga_chave)
        self.assertEqual(manifesto["registros"], 2)

    def test_rejeita_hash_alterado_e_chave_orfa_com_hash_atualizado(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        caminho = pasta / "FatoCAT.csv"
        linhas = self.csv(pasta, "FatoCAT")
        linhas[0]["cbo_key"] = "orfao"
        with caminho.open("w", encoding="utf-8", newline="") as stream:
            escritor = csv.DictWriter(stream, fieldnames=dimensional.SCHEMAS["FatoCAT"], delimiter=";")
            escritor.writeheader()
            escritor.writerows(linhas)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            dimensional.validar_snapshot(pasta, manifesto)
        manifesto["tabelas"]["FatoCAT"].update(sha256=digest(caminho), bytes=caminho.stat().st_size)
        with self.assertRaisesRegex(ValueError, "órfã"):
            dimensional.validar_snapshot(pasta, manifesto)

    def test_rejeita_colisao_preservando_ponteiro(self):
        dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        anterior = ponteiro.read_bytes()
        self.gravar_fonte(identidade="nova")
        original = dimensional._registro_anatomia

        def forcar_colisao(registro):
            return (1, *original(registro)[1:])

        with patch.object(dimensional, "_registro_anatomia", side_effect=forcar_colisao):
            with self.assertRaisesRegex(ValueError, "Colisão"):
                dimensional.publicar(self.raiz)
        self.assertEqual(ponteiro.read_bytes(), anterior)

    def test_rejeita_arquivo_extra_e_schema_reordenado(self):
        pasta, manifesto = dimensional.publicar(self.raiz)
        extra = pasta / "outra-publicacao.csv"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "fora do contrato"):
            dimensional.validar_snapshot(pasta, manifesto)
        extra.unlink()
        caminho = pasta / "DimCBO.csv"
        texto = caminho.read_text(encoding="utf-8").replace("Chave;Rotulo", "Rotulo;Chave", 1)
        caminho.write_text(texto, encoding="utf-8")
        manifesto["tabelas"]["DimCBO"].update(sha256=digest(caminho), bytes=caminho.stat().st_size)
        with self.assertRaisesRegex(ValueError, "Esquema"):
            dimensional.validar_snapshot(pasta, manifesto)

    def _referencias_v3(self, pasta):
        cbo = pasta / "estrutura-cbo.zip"
        membros = {
            "CBO2002 - Grande Grupo.csv": "CODIGO;TITULO\r\n1;Grupo\r\n",
            "CBO2002 - SubGrupo Principal.csv": "CODIGO;TITULO\r\n12;Subgrupo principal\r\n",
            "CBO2002 - SubGrupo.csv": "CODIGO;TITULO\r\n123;Subgrupo\r\n",
            "CBO2002 - Familia.csv": "CODIGO;TITULO\r\n1234;Família\r\n",
            "CBO2002 - Ocupacao.csv": "CODIGO;TITULO\r\n123456;Ocupação\r\n",
        }
        from scripts.cat.cbo_enriquecimento import ARQUIVOS
        with zipfile.ZipFile(cbo, "w", zipfile.ZIP_DEFLATED) as arquivo:
            for membro in ARQUIVOS.values():
                arquivo.writestr(membro, membros[membro].encode("cp1252"))
        cnae = pasta / "classes-cnae.json"
        cnae.write_text(json.dumps([{
            "id": "12345", "descricao": "Classe CNAE de teste",
            "grupo": {"id": "123", "descricao": "Grupo de teste", "divisao": {
                "id": "12", "descricao": "Divisão de teste", "secao": {
                    "id": "A", "descricao": "Seção de teste"}}},
        }]), encoding="utf-8")
        return cbo, cnae

    def _candidato_geo(self, raiz, base_v3, manifesto_base):
        from scripts.cat import geografia_materializacao as geo

        pasta = raiz / "data/temporarios/candidato-geografia-fixture"
        pasta.mkdir(parents=True)
        fato_path = base_v3 / "FatoCAT.csv"
        with fato_path.open(encoding="utf-8-sig", newline="") as stream:
            linhas_base = list(csv.DictReader(stream, delimiter=";"))
        linhas_fato = []
        linhas_auditoria = []
        for indice, linha in enumerate(linhas_base, 1):
            posicao = str(indice)
            chave = "11" if indice < len(linhas_base) else dimensional.AUSENTE
            status = "Correspondência oficial" if chave == "11" else "Ausente"
            linhas_fato.append({**linha, "posicao_linha_origem": posicao, "uf_empregador_key": chave})
            linhas_auditoria.append({
                "arquivo_origem": linha["arquivo_origem"], "recurso_id": "fixture",
                "posicao_linha_origem": posicao, "uf_empregador_original": "Estado teste" if chave == "11" else "",
                "StatusCorrespondenciaUF": status,
            })
        linhas_uf = [
            {"Chave": "11", "CodigoIBGE_UF": "11", "SiglaUF": "UF", "NomeUFOficial": "Estado teste",
             "RegiaoBrasileira": "Região teste", "StatusCorrespondenciaUF": "Correspondência oficial"},
            {"Chave": dimensional.AUSENTE, "CodigoIBGE_UF": "", "SiglaUF": "",
             "NomeUFOficial": "Sem informação", "RegiaoBrasileira": "", "StatusCorrespondenciaUF": "Ausente"},
            {"Chave": "§SEM_CORRESPONDENCIA§", "CodigoIBGE_UF": "", "SiglaUF": "",
             "NomeUFOficial": "Sem correspondência", "RegiaoBrasileira": "",
             "StatusCorrespondenciaUF": "Sem correspondência"},
        ]
        def escrever(nome, colunas, linhas):
            caminho = pasta / f"{nome}.csv"
            with caminho.open("w", encoding="utf-8", newline="") as stream:
                escritor = csv.DictWriter(stream, fieldnames=colunas, delimiter=";", lineterminator="\r\n")
                escritor.writeheader()
                escritor.writerows(linhas)
            return {"arquivo": caminho.name, "linhas": len(linhas), "bytes": caminho.stat().st_size,
                    "sha256": dimensional.digest(caminho)}
        tabelas = {
            "FatoCAT": escrever("FatoCAT", list(dimensional.SCHEMA_FATO_CANDIDATO_GEO), linhas_fato),
            "DimUFEmpregador": escrever("DimUFEmpregador", list(dimensional.COLUNAS_DIM_UF), linhas_uf),
            "AuditoriaGeografiaUF": escrever("AuditoriaGeografiaUF", list(dimensional.COLUNAS_AUDITORIA_UF), linhas_auditoria),
        }
        refs = {"api_uf_sha256": "a" * 64, "dtb_zip_sha256": "b" * 64, "dtb_ods_sha256": "c" * 64}
        manifesto = {
            "contrato": "cat-geografia-candidato-v2", "estado": "candidato_local_nao_promovido",
            "politica": "B-2026-v1", "registros": len(linhas_fato), "tabelas": tabelas,
            "origem": {"manifesto_plano_sha256": "d" * 64, "snapshot_plano": "plano-test",
                       "snapshot_dimensional_base": base_v3.name,
                       "manifesto_dimensional_base_sha256": dimensional.digest(base_v3 / "manifesto.json"),
                       "manifesto_v2_sha256": manifesto_base["origem"]["sha256_manifesto_v2"],
                       "fato_base_sha256": manifesto_base["tabelas"]["FatoCAT"]["sha256"],
                       "referencias_uf": refs},
            "correspondencia_individual": {
                "nao_define_identidade_de_acidente_ou_trabalhador": True,
                "transformacao_origem_reexecutada_linha_a_linha": True,
                "campos_publicacao_plana_reconciliados": ["data_acidente"],
            },
            "geografia": {"campo_fonte": "P20 UF Munic. Empregador",
                          "semantica": "UF cadastral do município do empregador",
                          "chave_fato": "uf_empregador_key", "campo_chave_fato_tecnico": "posicao_linha_origem",
                          "status_contagens": {"Correspondência oficial": len(linhas_fato) - 1, "Ausente": 1},
                          "dimensao_grupo": "DimUFEmpregador"},
            "privacidade": {"campos_pessoais_persistidos": False, "microdados_cat_publicos": False},
        }
        manifesto["identidade"] = hashlib.sha256((
            f"{manifesto['contrato']}\n{manifesto_base['identidade_publicacao']}\n"
            f"{manifesto['origem']['manifesto_plano_sha256']}\n{refs['api_uf_sha256']}\n{refs['dtb_zip_sha256']}\n"
        ).encode()).hexdigest()
        (pasta / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return pasta, geo

    def test_publica_v3_isolado_com_procedencia_sem_ativar(self):
        linhas = [
            {**self.registro, "cbo_codigo": "123456", "cnae_codigo": "1234"},
            {**self.registro, "cbo_codigo": "", "cnae_codigo": "0000",
             "regiao_visualizavel": "nao", "status_mapeamento_anatomico": "ausente"},
        ]
        self.gravar_fonte(identidade="v3", linhas=linhas)
        snapshot_v2, manifesto_v2 = dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        ponteiro_antes = ponteiro.read_bytes()
        with TemporaryDirectory() as refs:
            cbo, cnae = self._referencias_v3(Path(refs))
            destino, manifesto = dimensional.publicar_v3(self.raiz, cbo, cnae)
            self.assertTrue(destino.name.startswith("snapshot-v3-"))
            self.assertFalse(manifesto["ativado"])
            self.assertEqual(manifesto["contrato"], dimensional.CONTRATO_V3)
            self.assertEqual(manifesto["origem"]["snapshot_v2"], snapshot_v2.name)
            self.assertEqual(manifesto["origem"]["identidade_v2"], manifesto_v2["identidade_publicacao"])
            self.assertEqual(manifesto["referencias"]["CBO"]["sha256"], dimensional.digest(cbo).upper())
            self.assertEqual(manifesto["referencias"]["CNAE"]["sha256"], dimensional.digest(cnae))
            self.assertEqual(ponteiro.read_bytes(), ponteiro_antes)
            self.assertEqual((destino / "FatoCAT.csv").read_bytes(), (snapshot_v2 / "FatoCAT.csv").read_bytes())
            for nome in set(dimensional.SCHEMAS) - {"DimCBO", "DimCNAE"}:
                self.assertEqual((destino / f"{nome}.csv").read_bytes(),
                                 (snapshot_v2 / f"{nome}.csv").read_bytes())
            cbo_rows = self.csv_v3(destino, "DimCBO", manifesto)
            ocupacao = next(l for l in cbo_rows if l["cbo_codigo"] == "123456")
            self.assertEqual(ocupacao["Rotulo"], "123456")
            self.assertEqual(ocupacao["TituloOficialCBO"], "Ocupação")
            self.assertEqual(ocupacao["CodigoGrandeGrupoCBO"], "1")
            cnae_rows = self.csv_v3(destino, "DimCNAE", manifesto)
            classe = next(l for l in cnae_rows if l["cnae_codigo"] == "1234")
            self.assertEqual(classe["cnae_codigo"], "1234")
            self.assertEqual(classe["codigo_classe_ibge"], "12345")
            self.assertEqual(classe["descricao_classe_ibge"], "Classe CNAE de teste")
            dimensional.validar_snapshot_v3(destino, manifesto)
            identidade_invalida = dict(manifesto)
            identidade_invalida["identidade_publicacao"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "Snapshot candidato v3"):
                dimensional.validar_snapshot_v3(destino, identidade_invalida)
            cbo_path = destino / "DimCBO.csv"
            cbo_bytes_originais = cbo_path.read_bytes()
            metadados_cbo_originais = dict(manifesto["tabelas"]["DimCBO"])
            with cbo_path.open(encoding="utf-8-sig", newline="") as stream:
                linhas_adulteradas = list(csv.DictReader(stream, delimiter=";"))
            next(l for l in linhas_adulteradas if l["cbo_codigo"] == "123456")["Rotulo"] = "Rótulo alterado"
            with cbo_path.open("w", encoding="utf-8", newline="") as stream:
                escritor = csv.DictWriter(stream, fieldnames=manifesto["tabelas"]["DimCBO"]["colunas"],
                                          delimiter=";", lineterminator="\r\n")
                escritor.writeheader()
                escritor.writerows(linhas_adulteradas)
            manifesto["tabelas"]["DimCBO"].update(bytes=cbo_path.stat().st_size, sha256=dimensional.digest(cbo_path))
            try:
                with self.assertRaisesRegex(ValueError, "Atributos locais originais"):
                    dimensional.validar_snapshot_v3(destino, manifesto)
            finally:
                cbo_path.write_bytes(cbo_bytes_originais)
                manifesto["tabelas"]["DimCBO"] = metadados_cbo_originais
            self.assertEqual(dimensional.publicar_v3(self.raiz, cbo, cnae), (destino, manifesto))
            with patch.object(dimensional, "VERSAO_REGRAS_V3", "cat-dimensional-v3-enriquecimento-r2"):
                with self.assertRaisesRegex(ValueError, "fora do contrato"):
                    dimensional.validar_snapshot_v3(destino, manifesto)
                novo_destino, novo_manifesto = dimensional.publicar_v3(self.raiz, cbo, cnae)
                self.assertNotEqual(novo_destino, destino)
                self.assertNotEqual(novo_manifesto["identidade_publicacao"], manifesto["identidade_publicacao"])
                self.assertEqual(novo_manifesto["versao_regras"], "cat-dimensional-v3-enriquecimento-r2")
        self.assertEqual(ponteiro.read_bytes(), ponteiro_antes)

    def test_falha_v3_nao_ativa_nem_deixa_snapshot_parcial(self):
        dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        bytes_ponteiro = ponteiro.read_bytes()
        with TemporaryDirectory() as refs:
            refs = Path(refs)
            cbo = refs / "cbo-invalido.zip"
            cbo.write_bytes(b"invalid zip")
            cnae = refs / "cnae.json"
            cnae.write_text("[]", encoding="utf-8")
            with self.assertRaises(zipfile.BadZipFile):
                dimensional.publicar_v3(self.raiz, cbo, cnae)
        self.assertEqual(ponteiro.read_bytes(), bytes_ponteiro)
        self.assertFalse(any(item.name.startswith(".preparacao-v3-") for item in self.base.iterdir()))
        self.assertFalse(any(item.name.startswith("snapshot-v3-") for item in self.base.iterdir()))

    def test_publica_v3_unificado_com_geografia_sem_ativar(self):
        linhas = [
            {**self.registro, "cbo_codigo": "123456", "cnae_codigo": "1234"},
            {**self.registro, "cbo_codigo": "123456", "cnae_codigo": "1234",
             "regiao_visualizavel": "nao", "status_mapeamento_anatomico": "ausente"},
        ]
        self.gravar_fonte(identidade="geo-v3", linhas=linhas)
        snapshot_v2, manifesto_v2 = dimensional.publicar(self.raiz)
        ponteiro = self.base / "manifesto.json"
        bytes_ponteiro = ponteiro.read_bytes()
        with TemporaryDirectory() as refs:
            cbo, cnae = self._referencias_v3(Path(refs))
            base_v3, manifesto_base = dimensional.publicar_v3(self.raiz, cbo, cnae)
            candidato, geo = self._candidato_geo(self.raiz, base_v3, manifesto_base)
            summary = {
                "validado": True, "registros": manifesto_base["registros"],
                "campos_bruto_plano_reconciliados_linha_a_linha": ["data_acidente"],
                "atributos_fato_anteriores_preservados_linha_a_linha": True,
                "chave_origem_composta_unica_por_ordem_validada": True,
                "dimensao_uf_reconciliada_com_ibge": True,
            }
            with patch.object(geo, "validar_candidato", return_value=summary):
                destino, manifesto = dimensional.publicar_v3_geografia(self.raiz, base_v3, candidato)
            self.assertTrue(destino.name.startswith("snapshot-v3-"))
            self.assertEqual(manifesto["versao_regras"], dimensional.VERSAO_REGRAS_V3_GEO)
            self.assertFalse(manifesto["ativado"])
            self.assertEqual(manifesto["registros"], 2)
            self.assertIn("DimUFEmpregador", manifesto["tabelas"])
            self.assertIn("uf_empregador_key", manifesto["tabelas"]["FatoCAT"]["colunas"])
            self.assertNotIn("posicao_linha_origem", manifesto["tabelas"]["FatoCAT"]["colunas"])
            self.assertIn("posicao_linha_origem", manifesto["tabelas"]["AuditoriaGeografiaUF"]["colunas"])
            self.assertEqual(manifesto["referencias"]["IBGE"]["hashes"],
                             json.loads((candidato / "manifesto.json").read_text(encoding="utf-8"))["origem"]["referencias_uf"])
            self.assertEqual((destino / "manifesto-geografia.json").read_bytes(),
                             (candidato / "manifesto.json").read_bytes())
            with (destino / "FatoCAT.csv").open(encoding="utf-8-sig", newline="") as stream:
                fato_final = list(csv.DictReader(stream, delimiter=";"))
            self.assertEqual(fato_final[0]["uf_empregador_key"], "11")
            self.assertEqual(fato_final[-1]["uf_empregador_key"], dimensional.AUSENTE)
            self.assertEqual(len(fato_final), 2)
            self.assertEqual((destino / "AuditoriaGeografiaUF.csv").read_bytes(),
                             (candidato / "AuditoriaGeografiaUF.csv").read_bytes())
            dimensional.validar_snapshot_v3(destino, manifesto)
            self.assertEqual((self.base / "manifesto.json").read_bytes(), bytes_ponteiro)
            self.assertEqual(manifesto["origem"]["snapshot_v2"], snapshot_v2.name)
            self.assertEqual(manifesto["origem"]["identidade_v2"], manifesto_v2["identidade_publicacao"])
        self.assertEqual((self.base / "manifesto.json").read_bytes(), bytes_ponteiro)

    def test_cli_v3_so_oferece_geracao_sem_ativacao(self):
        saida = io.StringIO()
        manifesto = {"ativado": False, "versao_regras": dimensional.VERSAO_REGRAS_V3,
                     "identidade_publicacao": "a" * 64, "registros": 2,
                     "tabelas": {"DimCBO": {"linhas": 1}, "DimCNAE": {"linhas": 1}}}
        with patch.object(dimensional, "publicar_v3", return_value=(self.base / "snapshot-v3-aaaaaaaaaaaaaaaaaaaaaaaa", manifesto)) as chamada:
            with redirect_stdout(saida):
                resultado = dimensional.main([
                    "publicar-v3", "--raiz", str(self.raiz),
                    "--manifesto-referencias", str(self.raiz / "data/referencias-oficiais/manifesto-fixture.json"),
                ])
        self.assertEqual(resultado, 0)
        chamada.assert_called_once()
        self.assertEqual(chamada.call_args.kwargs, {"manifesto_referencias": self.raiz / "data/referencias-oficiais/manifesto-fixture.json"})
        self.assertFalse(json.loads(saida.getvalue())["ativado"])
        erro = io.StringIO()
        with redirect_stderr(erro), self.assertRaises(SystemExit):
            dimensional.main(["publicar-v3", "--manifesto-referencias", "referencias.json", "--ativar"])

    def test_cli_geografico_so_compõe_snapshot_sem_configurar(self):
        saida = io.StringIO()
        manifesto = {"ativado": False, "versao_regras": dimensional.VERSAO_REGRAS_V3_GEO,
                     "identidade_publicacao": "b" * 64, "registros": 1,
                     "tabelas": {"DimCBO": {"linhas": 1}, "DimCNAE": {"linhas": 1}}}
        candidato = self.raiz / "data/temporarios/candidato-geografia-fixture"
        with patch.object(dimensional, "publicar_v3_geografia", return_value=(self.base / "snapshot-v3-bbbbbbbbbbbbbbbbbbbbbbbb", manifesto)) as chamada:
            with redirect_stdout(saida):
                resultado = dimensional.main([
                    "publicar-v3-geografia", "--raiz", str(self.raiz),
                    "--base-v3", "snapshot-v3-aaaaaaaaaaaaaaaaaaaaaaaa",
                    "--candidato-geografia", str(candidato),
                ])
        self.assertEqual(resultado, 0)
        chamada.assert_called_once_with(
            self.raiz.resolve(), self.base / "snapshot-v3-aaaaaaaaaaaaaaaaaaaaaaaa", candidato,
        )
        self.assertFalse(json.loads(saida.getvalue())["ativado"])
        erro = io.StringIO()
        with redirect_stderr(erro), self.assertRaises(SystemExit):
            dimensional.main([
                "publicar-v3-geografia", "--base-v3", "snapshot-v3-aaaaaaaaaaaaaaaaaaaaaaaa",
                "--candidato-geografia", str(candidato), "--ativar",
            ])

    def csv_v3(self, pasta, tabela, manifesto):
        with (pasta / f"{tabela}.csv").open(encoding="utf-8-sig", newline="") as stream:
            leitor = csv.DictReader(stream, delimiter=";")
            self.assertEqual(leitor.fieldnames, manifesto["tabelas"][tabela]["colunas"])
            return list(leitor)
