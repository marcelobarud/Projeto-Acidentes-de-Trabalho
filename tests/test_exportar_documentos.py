"""Testes de contrato da CLI scripts/exportar_documentos.py."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import zipfile
import unittest
from pathlib import Path
from unittest import mock


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "exportar_documentos.py"
DESTINATION = "docs/Ultimos_Documentos"
ARCHIVE = "docs/Ultimos_Documentos.zip"
MANIFEST = "COMMIT.md"


class ExportarDocumentosTests(unittest.TestCase):
    """Executa a CLI em clones temporários de repositórios Git pequenos."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="exportar-documentos-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo com espaço"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / "docs").mkdir()
        shutil.copy2(SCRIPT, self.root / "scripts" / SCRIPT.name)
        (self.root / ".gitignore").write_text(
            "/docs/Ultimos_Documentos/\n/docs/Ultimos_Documentos.zip\n", encoding="utf-8"
        )
        self.git("init", "-q")
        self.git("config", "user.name", "Testes")
        self.git("config", "user.email", "testes@example.invalid")

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return result.stdout.strip()

    def put(self, relative_path: str, content: str) -> Path:
        path = self.root / Path(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def commit(self, message: str = "snapshot") -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def run_cli(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(self.root / "scripts" / SCRIPT.name)],
            cwd=self.root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @property
    def destination(self) -> Path:
        return self.root / Path(DESTINATION)

    @property
    def archive(self) -> Path:
        return self.root / Path(ARCHIVE)

    @property
    def manifest_path(self) -> Path:
        return self.destination / MANIFEST

    def manifest_text(self) -> str:
        self.assertTrue(self.manifest_path.is_file(), "COMMIT.md não foi criado")
        return self.manifest_path.read_text(encoding="utf-8")

    def assert_cli_ok(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(
            result.returncode,
            0,
            msg=f"CLI falhou. stdout={result.stdout!r}; stderr={result.stderr!r}",
        )

    def test_adiciona_modifica_renomeia_e_registra_exclusao(self) -> None:
        self.put("docs/modificado.md", "conteúdo antes\n")
        self.put("docs/antigo.md", "documento para renomear\n")
        self.put("docs/removido.md", "documento para excluir\n")
        self.put("data/tabela.csv", "id,valor\n1,antigo\n")
        self.commit("base")

        self.put("docs/modificado.md", "conteúdo atual\n")
        self.put("docs/adicionado.md", "documento novo\n")
        self.git("mv", "docs/antigo.md", "docs/novo nome.md")
        (self.root / "docs" / "removido.md").unlink()
        self.commit("alterações documentais")

        result = self.run_cli()
        self.assert_cli_ok(result)
        manifest = self.manifest_text()
        for path in (
            "docs/modificado.md",
            "docs/adicionado.md",
            "docs/antigo.md",
            "docs/novo nome.md",
            "docs/removido.md",
        ):
            with self.subTest(path=path):
                self.assertIn(path, manifest)

        self.assertEqual(
            (self.destination / "docs" / "modificado.md").read_text(encoding="utf-8"),
            "conteúdo atual\n",
        )
        self.assertEqual(
            (self.destination / "docs" / "adicionado.md").read_text(encoding="utf-8"),
            "documento novo\n",
        )
        self.assertEqual(
            (self.destination / "docs" / "novo nome.md").read_text(encoding="utf-8"),
            "documento para renomear\n",
        )
        self.assertFalse((self.destination / "docs" / "antigo.md").exists())
        self.assertFalse((self.destination / "docs" / "removido.md").exists())
        self.assert_archive_matches_folder()

    def test_nao_exporta_dados_pbip_ou_configuracao_de_scripts(self) -> None:
        self.put("data/amostra.csv", "id,valor\n1,antes\n")
        self.put("powerbi/Projeto.pbip", "versão inicial\n")
        self.put("scripts/config.toml", "modo = 'inicial'\n")
        self.commit("base")

        self.put("data/amostra.csv", "id,valor\n1,depois\n")
        self.put("powerbi/Projeto.pbip", "versão alterada\n")
        self.put("scripts/config.toml", "modo = 'alterado'\n")

        result = self.run_cli()
        self.assert_cli_ok(result)
        manifest = self.manifest_text()
        for path in ("data/amostra.csv", "powerbi/Projeto.pbip", "scripts/config.toml"):
            with self.subTest(path=path):
                self.assertNotIn(path, manifest)
                self.assertFalse((self.destination / path).exists())

    def test_commit_sem_documentos_nao_exporta_arquivos_de_dados(self) -> None:
        (self.root / "docs").rmdir()
        self.put("data/valores.csv", "valor\n1\n")
        self.put("README.md", "visão geral\n")
        self.commit("base")
        self.put("data/valores.csv", "valor\n2\n")
        commit_hash = self.commit("somente dados")
        self.assertFalse((self.root / "docs").exists())

        result = self.run_cli()
        self.assert_cli_ok(result)
        manifest = self.manifest_text()
        self.assertNotIn("data/valores.csv", manifest)
        self.assertFalse((self.destination / "data" / "valores.csv").exists())
        self.assertTrue(
            commit_hash in manifest or commit_hash[:12] in manifest,
            "o manifesto deve identificar o commit processado pelo hash",
        )
        with zipfile.ZipFile(self.archive) as zipped:
            self.assertEqual(zipped.namelist(), [MANIFEST])

    def test_documentos_estruturados_exigem_caminho_literal_permitido(self) -> None:
        allowed = {f"docs/dados/{name}.json" for name in ("amostras-cat", "inventario-cat", "qualidade-cat-piloto",
                                                         "qualidade-cat-2026", "cenarios-cat-2026")}
        for name in allowed | {"docs/dados/interno.json", "docs/dados/dicionario.csv",
                               "docs/qualidade-cat-piloto.json", "data/inventario-cat.json"}:
            self.put(name, "{}\n")
        self.commit("documentação estruturada")
        self.assert_cli_ok(self.run_cli())
        with zipfile.ZipFile(self.archive) as zipped:
            self.assertEqual(set(zipped.namelist()), allowed | {MANIFEST})

    def test_exporta_apenas_os_documentos_web_autorizados(self) -> None:
        allowed = {
            "web/README.md",
            "web/arquitetura.md",
            "web/avaliacao-comparativa.md",
            "web/direcao-visual.md",
            "web/equivalencia-analitica.md",
        }
        excluded = {
            "web/outro.md",
            "web/package.json",
            "web/src/main.ts",
            "web/dist/README.md",
            "web/data/amostra.csv",
        }
        for path in allowed | excluded:
            self.put(path, "conteúdo de teste\n")
        self.commit("planejamento Web")

        self.assert_cli_ok(self.run_cli())
        with zipfile.ZipFile(self.archive) as zipped:
            self.assertEqual(set(zipped.namelist()), allowed | {MANIFEST})
        self.assert_archive_matches_folder()

    def test_execucao_sem_alteracoes_e_idempotente_para_arquivos_e_manifesto(self) -> None:
        self.put("docs/guia.md", "guia atual\n")
        self.commit("documentação")
        first = self.run_cli()
        self.assert_cli_ok(first)
        first_tree = self._output_snapshot()
        second = self.run_cli()
        self.assert_cli_ok(second)
        self.assertEqual(self._output_snapshot(), first_tree)
        first_archive = self.archive.read_bytes()
        self.assert_cli_ok(self.run_cli())
        self.assertEqual(self.archive.read_bytes(), first_archive)

    def test_caminho_unicode_com_espacos_e_copiado_e_listado(self) -> None:
        relative = "docs/Notas da revisão/ação e segurança.md"
        content = "Conteúdo UTF-8: revisão, prevenção e ação.\n"
        self.put(relative, content)
        self.commit("base")
        self.put(relative, content + "Atualizado.\n")
        self.commit("atualiza documento Unicode")

        result = self.run_cli()
        self.assert_cli_ok(result)
        self.assertEqual(
            (self.destination / relative).read_text(encoding="utf-8"),
            content + "Atualizado.\n",
        )
        self.assertIn(relative, self.manifest_text())
        self.assert_archive_matches_folder()

    def test_remove_export_antigo_que_nao_pertence_ao_conjunto_atual(self) -> None:
        self.put("docs/atual.md", "atual\n")
        self.commit("base")
        self.put("docs/atual.md", "atualizado\n")
        self.commit("atualiza documento")
        self.assert_cli_ok(self.run_cli())

        stale = self.destination / "docs" / "obsoleto.md"
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_text("não deve permanecer\n", encoding="utf-8")
        self.assert_cli_ok(self.run_cli())

        self.assertFalse(stale.exists())
        self.assertTrue((self.destination / "docs" / "atual.md").is_file())

    def test_staged_e_worktree_diferentes_de_head_nao_alteram_export_do_commit(self) -> None:
        self.put("docs/arquivo.md", "HEAD\n")
        self.commit("base")
        self.put("docs/arquivo.md", "versão staged\n")
        self.git("add", "docs/arquivo.md")
        self.put("docs/arquivo.md", "versão no worktree\n")

        result = self.run_cli()
        self.assert_cli_ok(result)
        self.assertEqual(
            (self.destination / "docs" / "arquivo.md").read_text(encoding="utf-8"),
            "HEAD\n",
        )

    def test_nao_sobrescreve_destino_existente_nao_vazio_sem_manifesto(self) -> None:
        self.put("docs/arquivo.md", "documento\n")
        self.commit("base")
        self.put("docs/arquivo.md", "alterado\n")
        self.destination.mkdir()
        sentinel = self.destination / "preservar.txt"
        sentinel.write_text("conteúdo protegido\n", encoding="utf-8")

        result = self.run_cli()

        self.assertNotEqual(result.returncode, 0, "destino inseguro deve ser recusado")
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "conteúdo protegido\n")
        self.assertEqual(sorted(p.name for p in self.destination.iterdir()), ["preservar.txt"])

    def test_preserva_alias_minusculo_rastreado_no_git(self) -> None:
        self.put("docs/arquivo.md", "documento\n")
        self.put(
            "docs/ultimos_documentos/COMMIT.md",
            "# Exportação documental por commit\n\nmanifesto anterior\n",
        )
        sentinel = self.put("docs/ultimos_documentos/protegido.txt", "não remover\n")
        self.commit("base com alias de destino rastreado")

        result = self.run_cli()

        self.assertNotEqual(result.returncode, 0, "alias rastreado deve ser recusado")
        self.assertEqual(
            sentinel.read_text(encoding="utf-8"),
            "não remover\n",
        )
        self.assertEqual(
            (self.root / "docs" / "ultimos_documentos" / MANIFEST).read_text(encoding="utf-8"),
            "# Exportação documental por commit\n\nmanifesto anterior\n",
        )

    def test_head_mudando_antes_da_publicacao_nao_deixa_export_parcial(self) -> None:
        self.put("docs/arquivo.md", "documento\n")
        self.commit("documentação")
        module = self.load_exporter()
        original_revision = module.current_revision(self.root)
        changed_revision = ("0" * len(original_revision[0]), original_revision[1])

        with mock.patch.object(
            module,
            "current_revision",
            side_effect=[original_revision, changed_revision],
        ):
            with self.assertRaisesRegex(RuntimeError, "HEAD ou a branch mudou"):
                module.export(self.root)

        self.assertFalse(self.destination.exists())
        self.assertFalse(list(self.root.glob(".exportacao-docs-*")))

    def test_head_mudando_apos_a_troca_restaura_export_anterior(self) -> None:
        self.put("docs/arquivo.md", "exportação anterior\n")
        self.commit("documentação anterior")
        self.assert_cli_ok(self.run_cli())
        previous = self._output_snapshot()
        self.put("docs/arquivo.md", "documento novo\n")
        self.commit("documentação nova")
        module = self.load_exporter()
        current = module.current_revision(self.root)
        changed = ("0" * len(current[0]), current[1])
        previous_archive = self.archive.read_bytes()
        with mock.patch.object(module, "current_revision", side_effect=[current, current, changed]):
            with self.assertRaisesRegex(RuntimeError, "HEAD ou a branch mudou"):
                module.export(self.root)
        self.assertEqual(self._output_snapshot(), previous)
        self.assertEqual(self.archive.read_bytes(), previous_archive)
        self.assertFalse(list(self.root.glob(".exportacao-docs-*")))

    def test_rejeita_colisao_de_caixa_em_diretorios_do_git(self) -> None:
        module = self.load_exporter()
        changes = [
            module.Change("A", name, name, "100644", "0" * 40)
            for name in ("docs/Pasta/primeiro.md", "docs/pasta/segundo.md")
        ]
        with self.assertRaisesRegex(ValueError, "mesma grafia no Windows"):
            module.collect(changes)

    def test_substitui_exportacao_anterior_e_zip_sem_acumular_arquivos(self) -> None:
        self.put("docs/antigo.md", "versão anterior\n")
        self.commit("anterior")
        self.assert_cli_ok(self.run_cli())
        self.put("docs/novo.md", "versão atual\n")
        (self.root / "docs" / "antigo.md").unlink()
        self.commit("atual")
        self.assert_cli_ok(self.run_cli())
        self.assertFalse((self.destination / "docs" / "antigo.md").exists())
        self.assertFalse((self.destination / "docs" / "novo nome.md").exists())
        self.assert_archive_matches_folder()

    def test_falha_na_compactacao_preserva_pasta_e_zip_anteriores(self) -> None:
        self.put("docs/arquivo.md", "versão anterior\n")
        self.commit("anterior")
        self.assert_cli_ok(self.run_cli())
        before_folder = self._output_snapshot()
        before_archive = self.archive.read_bytes()
        self.put("docs/arquivo.md", "versão nova\n")
        self.commit("novo")
        module = self.load_exporter()
        with mock.patch.object(module, "write_archive", side_effect=OSError("zip indisponível")):
            with self.assertRaisesRegex(OSError, "zip indisponível"):
                module.export(self.root)
        self.assertEqual(self._output_snapshot(), before_folder)
        self.assertEqual(self.archive.read_bytes(), before_archive)
        self.assertFalse(list(self.root.glob(".exportacao-docs-*")))

    def test_execucoes_concorrentes_publicam_pasta_e_zip_validos(self) -> None:
        self.put("docs/arquivo.md", "documento concorrente\n")
        self.commit("documentação")
        results = []

        def run() -> None:
            results.append(self.run_cli())

        threads = [__import__("threading").Thread(target=run) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        for result in results:
            self.assert_cli_ok(result)
        self.assert_archive_matches_folder()

    def test_artefatos_de_exportacao_nunca_sao_documentos_de_entrada(self) -> None:
        module = self.load_exporter()
        self.assertFalse(module.is_document("docs/Ultimos_Documentos/docs/arquivo.md"))
        self.assertFalse(module.is_document("docs/Ultimos_Documentos.zip"))

    def test_somente_capturas_autorizadas_entram_na_exportacao(self) -> None:
        autorizadas = {
            "docs/design/capturas/proposta-a.png",
            "docs/design/capturas/proposta-b.png",
            "docs/design/capturas/proposta-c.png",
            "docs/design/capturas/refinamento-a.png",
            "docs/design/capturas/refinamento-b.png",
            "docs/design/capturas/refinamento-c.png",
            "docs/design/capturas/refinamento-a-detalhe.png",
            "docs/design/capturas/refinamento-b-detalhe.png",
            "docs/design/capturas/refinamento-c-detalhe.png",
            "docs/design/capturas/consolidada.png",
            "docs/design/capturas/consolidada-menu.png",
            "docs/design/capturas/consolidada-filtros.png",
            "docs/design/capturas/menu-recolhido.png",
            "docs/design/capturas/menu-expandido.png",
            "docs/design/capturas/menu-navegacao.png",
            "docs/design/capturas/visao-geral-recolhido.png",
            "docs/design/capturas/visao-geral-expandido.png",
            "docs/design/capturas/fase-4-2-2-pagina.png",
            "docs/design/capturas/fase-4-2-2-filtro.png",
            "docs/design/capturas/fase-4-2-2-detalhes.png",
            "docs/design/capturas/fase-4-2-2-cartoes.png",
            "docs/design/consolidacao/fundo-comum.svg",
            "docs/design/consolidacao/fundo-comum.png",
            "docs/design/consolidacao/icones.svg",
        }
        module = self.load_exporter()
        for caminho in autorizadas:
            with self.subTest(caminho=caminho):
                self.assertTrue(module.is_document(caminho))

        recusadas = {
            "docs/design/capturas/outra.png",
            "docs/design/capturas/fase-4-2-2-performance-raw.png",
            "docs/design/performance/resultado-bruto.csv",
            "docs/design/referencias/referencia-externa.png",
            "docs/design/consolidacao/outro.svg",
            "docs/design/consolidacao/outro.png",
            "docs/design/proposta-a.png",
            "powerbi/CAT 2026.Report/preview.png",
            "powerbi/CAT 2026.pbip",
        }
        for caminho in recusadas:
            with self.subTest(caminho=caminho):
                self.assertFalse(module.is_document(caminho))

    def test_exporta_apenas_as_capturas_autorizadas(self) -> None:
        autorizadas = (
            "docs/design/capturas/proposta-a.png",
            "docs/design/capturas/proposta-b.png",
            "docs/design/capturas/proposta-c.png",
            "docs/design/capturas/refinamento-a.png",
            "docs/design/capturas/refinamento-b.png",
            "docs/design/capturas/refinamento-c.png",
            "docs/design/capturas/refinamento-a-detalhe.png",
            "docs/design/capturas/refinamento-b-detalhe.png",
            "docs/design/capturas/refinamento-c-detalhe.png",
            "docs/design/capturas/consolidada.png",
            "docs/design/capturas/consolidada-menu.png",
            "docs/design/capturas/consolidada-filtros.png",
            "docs/design/capturas/menu-recolhido.png",
            "docs/design/capturas/menu-expandido.png",
            "docs/design/capturas/menu-navegacao.png",
            "docs/design/capturas/visao-geral-recolhido.png",
            "docs/design/capturas/visao-geral-expandido.png",
            "docs/design/capturas/fase-4-2-2-pagina.png",
            "docs/design/capturas/fase-4-2-2-filtro.png",
            "docs/design/capturas/fase-4-2-2-detalhes.png",
            "docs/design/capturas/fase-4-2-2-cartoes.png",
            "docs/design/consolidacao/fundo-comum.svg",
            "docs/design/consolidacao/fundo-comum.png",
            "docs/design/consolidacao/icones.svg",
        )
        for caminho in autorizadas:
            self.put(caminho, f"captura-{caminho[-5]}.png")
        self.put("docs/design/capturas/outra.png", "arbitraria")
        self.put("docs/design/capturas/menu-futuro.png", "nao autorizada")
        self.put("docs/design/capturas/fase-4-2-2-performance-raw.png", "bruto do Performance Analyzer")
        self.put("docs/design/performance/performance-analyzer.csv", "consulta,duracao\nHTML,279\n")
        self.put("docs/design/referencias/referencia-externa.png", "terceiro")
        self.put("powerbi/CAT 2026.Report/preview.png", "interno")
        self.put("powerbi/CAT 2026.pbip", "pbip")
        self.commit("capturas de propostas")

        self.assert_cli_ok(self.run_cli())
        expected = set(autorizadas) | {"COMMIT.md"}
        actual = {
            path.relative_to(self.destination).as_posix()
            for path in self.destination.rglob("*")
            if path.is_file()
        }
        self.assertEqual(actual, expected)
        self.assert_archive_matches_folder()

    def load_exporter(self):
        spec = importlib.util.spec_from_file_location(
            "exportar_documentos_under_test", SCRIPT
        )
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        self.addCleanup(sys.modules.pop, spec.name, None)
        spec.loader.exec_module(module)
        return module

    def _output_snapshot(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.destination).as_posix(): path.read_bytes()
            for path in sorted(self.destination.rglob("*"))
            if path.is_file()
        }

    def assert_archive_matches_folder(self) -> None:
        self.assertTrue(self.archive.is_file(), "ZIP de exportação não foi criado")
        expected = {
            path.relative_to(self.destination).as_posix(): path.read_bytes()
            for path in self.destination.rglob("*")
            if path.is_file()
        }
        with zipfile.ZipFile(self.archive) as zipped:
            self.assertEqual(set(zipped.namelist()), set(expected))
            self.assertEqual({name: zipped.read(name) for name in zipped.namelist()}, expected)


if __name__ == "__main__":
    unittest.main()
