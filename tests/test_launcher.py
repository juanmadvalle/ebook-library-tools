import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_organizer import epub


class LauncherTests(unittest.TestCase):
    def test_sibling_library_and_output_override(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            admin = base / "Management files"
            admin.mkdir()
            launcher = admin / "organizar_epub.py"
            shutil.copyfile(project / "examples" / launcher.name, launcher)
            shutil.copytree(project / "src/ebook_library_tools", admin / "ebook_library_tools")
            book = epub(base / "Novelas/Series/book.epub", title="First")
            epub(base / "Other/book.epub", title="Second")

            def invoke(*args):
                subprocess.run([sys.executable, str(launcher), *args], cwd=base,
                               check=True, capture_output=True, stdin=subprocess.DEVNULL)

            invoke()
            self.assertTrue(book.exists())
            self.assertFalse((admin / "organizar_epub.log").exists())
            invoke("--export-csv")
            invoke("--root", "Other", "--export-csv", "--output-dir", ".")
            for folder, title in ((admin, "First"), (base, "Second")):
                path, = folder.glob("goodreads_import_*.csv")
                with path.open(encoding="utf-8-sig", newline="") as stream:
                    self.assertEqual([r["Title"] for r in csv.DictReader(stream)], [title])
            self.assertFalse(list((base / "Novelas").glob("*.csv")))
