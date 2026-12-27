"""Local launcher for the adjacent library collections."""
import logging
import sys
from pathlib import Path

from ebook_library_tools.cli import main

HERE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent


def run(args):
    collection = HERE.parent / "Novelas"
    if not any(a == "--root" or a.startswith("--root=") for a in args):
        args = ["--root", str(collection), *args]
    if "--export-csv" in args and not any(a == "--output-dir" or a.startswith("--output-dir=") for a in args):
        args += ["--output-dir", str(HERE)]
    changes = any(a.split("=")[0] in ("--apply", "--apply-plan", "--export-csv", "--restore", "--save-plan") for a in args)
    if changes:
        logging.basicConfig(filename=HERE / "organizar_epub.log", encoding="utf-8",
                            format="%(asctime)s %(message)s", level=logging.INFO)
    result = main(args)
    if changes:
        logging.info("Accion %s, resultado %s", [a.split("=")[0] for a in args if a.startswith("--")], result)
    return result


if __name__ == "__main__":
    code = run(sys.argv[1:])
    if len(sys.argv) == 1 and sys.stdin and sys.stdin.isatty():
        try:
            input("Vista previa de Novelas. Pulsa Intro para cerrar.")
        except EOFError:
            pass
    raise SystemExit(code)
