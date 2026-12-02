#!/usr/bin/env python3
"""Strip outputs and private metadata from Jupyter/Colab notebooks.

Usage:
    python scripts/strip_notebook_outputs.py path/to/notebook.ipynb [more.ipynb ...]
    python scripts/strip_notebook_outputs.py --all

Keeps cell order and source untouched. Removes:
  - outputs / execution_count
  - outputId, executionInfo, colab hints in cell metadata
  - Colab provenance metadata at notebook level

The result is deterministic, so committing after a sync produces clean diffs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def strip(nb: dict) -> dict:
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        meta = cell.get("metadata") or {}
        for key in ("outputId", "executionInfo", "colab", "ExecuteTime"):
            meta.pop(key, None)
        cell["metadata"] = meta

    nb_meta = nb.get("metadata") or {}
    nb_meta["colab"] = {"name": Path(nb.get("_path", "notebook.ipynb")).name}
    nb["metadata"] = nb_meta
    nb.pop("_path", None)
    return nb


def process(path: Path) -> None:
    nb = json.loads(path.read_text(encoding="utf-8"))
    nb["_path"] = str(path)
    cleaned = strip(nb)
    path.write_text(json.dumps(cleaned, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"stripped {path}")


def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args == ["--all"]:
        paths = sorted(Path.cwd().rglob("*.ipynb"))
        paths = [p for p in paths if ".ipynb_checkpoints" not in p.parts]
    else:
        paths = [Path(a) for a in args]
    missing = [p for p in paths if not p.is_file()]
    if missing:
        print("not found: " + ", ".join(str(p) for p in missing), file=sys.stderr)
        return 1
    for path in paths:
        process(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
