"""Offline format and Python-syntax check; never execute notebook cells."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

MAX_NOTEBOOK_BYTES = 5 * 1024 * 1024
MAX_JSON_DEPTH = 128


def check_json_depth(text):
    """Bound structural nesting before calling the recursive JSON parser."""
    depth = 0
    inside_string = escaped = False
    for character in text:
        if inside_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                inside_string = False
        elif character == '"':
            inside_string = True
        elif character in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError("Notebook JSON exceeds parser depth limits")
        elif character in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("Unbalanced JSON structure")
    # JSON syntax, including mismatched closing delimiters, is checked below.


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def invalid_json_constant(_value):
    raise ValueError("Nonstandard JSON numeric constant")


def inspect_notebook(path):
    """Return counts after parsing a bounded nbformat-4 file and compiling code."""
    path = Path(path)
    if path.suffix.lower() != ".ipynb":
        raise ValueError("Expected a .ipynb Jupyter notebook")
    with path.open("rb") as handle:
        payload = handle.read(MAX_NOTEBOOK_BYTES + 1)
    if len(payload) > MAX_NOTEBOOK_BYTES:
        raise ValueError("Notebook is larger than the 5 MiB offline check limit")
    try:
        text = payload.decode("utf-8-sig")
        check_json_depth(text)
        notebook = json.loads(text,
                              object_pairs_hook=unique_json_object,
                              parse_constant=invalid_json_constant)
    except (ValueError, RecursionError):
        raise ValueError("Notebook is not valid, unambiguous UTF-8 JSON within parser depth limits") from None
    if not isinstance(notebook, dict) or type(notebook.get("nbformat")) is not int or notebook.get("nbformat") != 4:
        raise ValueError("Expected a version-4 notebook object")
    cells = notebook.get("cells")
    if not isinstance(cells, list):
        raise ValueError("Notebook cells must be a list")
    code_count = 0
    for position, cell in enumerate(cells, start=1):
        if not isinstance(cell, dict) or cell.get("cell_type") not in ("code", "markdown", "raw"):
            raise ValueError(f"Invalid notebook cell {position}")
        if cell["cell_type"] != "code":
            continue
        source = cell.get("source")
        if isinstance(source, list) and all(isinstance(line, str) for line in source):
            source = "".join(source)
        if not isinstance(source, str):
            raise ValueError(f"Code cell {position} has invalid source")
        try:
            compile(source, f"cell-{position}", "exec", dont_inherit=True)
        except (SyntaxError, ValueError, RecursionError):
            # Do not echo source lines, outputs or embedded data in reports.
            raise ValueError(f"Code cell {position} does not compile as plain Python") from None
        code_count += 1
    if not code_count:
        raise ValueError("Notebook has no code cells")
    return len(cells), code_count


def inspect_export(path):
    """Use only the header to distinguish an historical HTML export."""
    path = Path(path)
    if path.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("Expected an .html historical export")
    with path.open("rb") as handle:
        header = handle.read(4096)
    if not re.search(rb"(?:<!doctype\s+html|<html\b)", header, re.IGNORECASE):
        raise ValueError("Historical export has no recognizable HTML header")


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.digest()


def main(argv=None):
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", default=root / "autoencoder-model(1).ipynb", type=Path)
    parser.add_argument("--export", default=root / "autoencoder-model-export.html", type=Path)
    parser.add_argument("--compare-dashboard", nargs=2, type=Path, metavar=("FIRST", "SECOND"),
                        help="Optionally compare two dashboard copies byte-for-byte by SHA-256")
    args = parser.parse_args(argv)
    try:
        total, code = inspect_notebook(args.notebook)
        inspect_export(args.export)
        if args.compare_dashboard:
            same = file_digest(args.compare_dashboard[0]) == file_digest(args.compare_dashboard[1])
            print("Dashboard copies:", "same SHA-256" if same else "different SHA-256")
            if not same:
                print("Preserve both copies and review their provenance.", file=sys.stderr)
                return 1
    except (OSError, ValueError) as error:
        print(f"Offline check failed: {error}", file=sys.stderr)
        return 1
    print(f"Notebook JSON and plain-Python syntax OK: {total} cells, {code} code cells")
    print("HTML export header OK. No notebook execution, training or output inspection.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
