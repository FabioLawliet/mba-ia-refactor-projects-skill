"""Confere um relatório: contagens, ordem de severidade e existência de cada arquivo:linha citado.

Uso: python check_report.py RELATORIO.md DIRETORIO_DO_CODIGO_ORIGINAL
"""
import re
import sys
from pathlib import Path

LEVELS = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]


def main(report_path, source_dir):
    text = Path(report_path).read_text(encoding="utf-8")
    errors = []
    found = re.findall(r"^### \[(\w+)\]", text, re.M)
    if found != sorted(found, key=LEVELS.index):
        errors.append("achados fora de ordem de severidade")
    for level in LEVELS:
        declared = int(re.search(rf"{level}: (\d+)", text).group(1))
        if declared != found.count(level):
            errors.append(f"{level}: declarado {declared}, encontrado {found.count(level)}")
    total = int(re.search(r"^Total: (\d+)", text, re.M).group(1))
    if total != len(found):
        errors.append(f"total declarado {total}, encontrado {len(found)}")
    references = 0
    file_lines = re.findall(r"^File: (.+)$", text, re.M)
    if len(file_lines) != len(found):
        errors.append("há achado sem linha File")
    for entry in file_lines:
        for part in entry.split(";"):
            name, _, ranges = part.strip().partition(":")
            path = Path(source_dir, name)
            if not path.is_file():
                errors.append(f"arquivo inexistente: {name}")
                continue
            size = len(path.read_text(encoding="utf-8").splitlines())
            for item in ranges.split(","):
                first, _, last = item.partition("-")
                references += 1
                if not 1 <= int(first) <= int(last or first) <= size:
                    errors.append(f"linha inválida: {name}:{item} (arquivo tem {size})")
    print(f"{report_path}: {len(found)} achados, {references} referências de linha, {len(errors)} erros")
    for error in errors:
        print("  - " + error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(*sys.argv[1:3]))
