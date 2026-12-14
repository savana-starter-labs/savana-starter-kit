import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import savana

ROOT = Path(__file__).resolve().parent
CAT = ROOT / "fontes.exemplo.json"


class StarterKit(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "savana.py"), str(CAT), *args],
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_fluxo(self):
        result = self.cli("--tema", "cerâmica")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[materiais]", result.stdout)
        self.assertIn("[oficinas]", result.stdout)
        self.assertNotIn("[biblioteca]", result.stdout)
        with tempfile.TemporaryDirectory() as d:
            draft = Path(d) / "rascunho.md"
            draft.write_text(result.stdout, encoding="utf-8")
            self.assertEqual(self.cli("--verificar", str(draft)).returncode, 0)
            draft.write_text(result.stdout.replace("aos sábados", "todos os dias"), encoding="utf-8")
            self.assertNotEqual(self.cli("--verificar", str(draft)).returncode, 0)

    def test_sem_evidencia(self):
        self.assertNotEqual(self.cli("--tema", "astronomia").returncode, 0)

    def test_rejeita_id_repetido(self):
        fontes = savana.catalogo(CAT)
        texto = savana.redigir("cerâmica", ["oficinas", "oficinas"], fontes)
        with self.assertRaises(ValueError):
            savana.verificar(texto, fontes)

    def test_rejeita_claim_sem_fonte(self):
        fontes = savana.catalogo(CAT)
        texto = savana.redigir("cerâmica", ["oficinas"], fontes)
        with self.assertRaises(ValueError):
            savana.verificar(texto + "- Uma afirmação sem fonte.\n", fontes)


if __name__ == "__main__":
    unittest.main()
