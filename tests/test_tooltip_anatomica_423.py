"""Regressão das identidades e dados da tooltip anatômica."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "powerbi/CAT 2026.Report/definition/pages"

class TooltipAnatomicaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        metadata = json.loads((PAGES / "pages.json").read_text(encoding="utf-8-sig"))
        pages = [PAGES / page for page in metadata["pageOrder"]]
        overview = [page for page in pages if json.loads(
            (page / "page.json").read_text(encoding="utf-8-sig")
        ).get("displayName") == "Visão geral"]
        if len(overview) != 1:
            raise AssertionError(f"Esperada uma página Visão geral; encontradas {len(overview)}")
        visuals = overview[0] / "visuals"
        deneb = []
        for path in visuals.glob("*/visual.json"):
            visual = json.loads(path.read_text(encoding="utf-8-sig"))
            if visual.get("visual", {}).get("visualType", "").lower().startswith("deneb"):
                deneb.append(visual)
        if len(deneb) != 1:
            raise AssertionError(f"Esperado um visual Deneb na Visão geral; encontrados {len(deneb)}")
        cls.visual = deneb[0]
        properties = cls.visual["visual"]["objects"]["vega"][0]["properties"]
        literal = properties["jsonSpec"]["expr"]["Literal"]["Value"]
        cls.spec = json.loads(literal[1:-1].replace("''", "'"))

    def test_contagens_numericas_sem_dupla_formatacao(self):
        mark = next(m for m in self.spec["marks"] if m.get("name") == "silhueta")
        tooltip = mark["encode"]["update"]["tooltip"]["signal"]
        for field in ("Registros de CAT",):
            self.assertIn("'" + field + "': datum['" + field + "']", tooltip)
            self.assertNotIn("format(datum['" + field + "']", tooltip)
        self.assertNotIn("entre elegíveis", tooltip)
        self.assertNotIn("Registros elegíveis à silhueta", tooltip)
        self.assertIn("Região anatômica", tooltip)
        self.assertIn("Participação no total de registros de CAT", tooltip)
        self.assertNotIn("title", self.spec["legends"][0])
        self.assertEqual(self.spec["legends"][0]["fill"], "intensidade")
        fields = [p["queryRef"] for p in self.visual["visual"]["query"]["queryState"]["dataset"]["projections"]]
        self.assertEqual(len(fields), len(set(fields)))
        self.assertIn("FatoCAT.Registros de CAT", fields)
        self.assertIn("FatoCAT.% da região no contexto geral", fields)

    def test_identidade_unica_de_lados_e_vistas(self):
        regions = next(s["value"] for s in self.spec["signals"] if s["name"] == "contornos")
        self.assertEqual(len(regions), 16)
        mark = next(m for m in self.spec["marks"] if m.get("name") == "silhueta")
        self.assertEqual(mark["from"]["data"], "regioesVisiveis")
        self.assertIn("datum.grupo_anatomico", mark["encode"]["update"]["path"]["signal"])

if __name__ == "__main__":
    unittest.main()
