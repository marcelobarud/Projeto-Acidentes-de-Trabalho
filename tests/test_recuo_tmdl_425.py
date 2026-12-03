"""Verifica que blocos M TMDL não terminem antes dos metadados."""
import unittest
from pathlib import Path

class RecuoTmdlTests(unittest.TestCase):
    def test_linhas_de_expressoes_multilinha_tem_recuo_tmdl(self):
        p=Path(__file__).resolve().parents[1]/"powerbi/CAT 2026.SemanticModel/definition/expressions.tmdl"
        lines=p.read_text(encoding="utf-8-sig").splitlines()
        active=False
        for line in lines:
            if line.startswith("expression "):
                active=line.rstrip().endswith("=")
                continue
            if active and line.startswith("\tlineageTag:"):
                active=False
                continue
            if active and line.strip():
                self.assertTrue(line.startswith("\t\t"), msg=f"Linha M sem recuo TMDL: {line.strip()[:80]}")

if __name__=="__main__":
    unittest.main()
