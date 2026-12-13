#!/usr/bin/env python3
"""Generate a Colab index.html for a notebook folder (GitHub Pages friendly).

Usage:
    python scripts/make_index.py <folder> "<Title>"

Each .ipynb becomes a link that opens it in Colab from the GitHub copy, so the
visitor lands on a read-only notebook and can use "Copy to Drive".
Grouped by subfolder, in filename order.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

OWNER_REPO = "santarabantoosoo/python_data_analysis"
BRANCH = "main"
COLAB = "https://colab.research.google.com/github"
BADGE = "https://colab.research.google.com/assets/colab-badge.svg"


def pretty(stem: str) -> str:
    return stem.replace("_", " ").replace("-", " ").strip().capitalize()


def href(path: Path) -> str:
    return f"{COLAB}/{OWNER_REPO}/blob/{BRANCH}/{path.as_posix()}"


def render(folder: Path, title: str) -> str:
    groups: dict[str, list[Path]] = {}
    for nb in sorted(folder.rglob("*.ipynb")):
        rel = nb.relative_to(folder)
        key = "" if len(rel.parts) == 1 else rel.parts[0]
        groups.setdefault(key, []).append(nb)

    rows = []

    # Standalone HTML lesson pages live beside the notebooks and are served by
    # GitHub Pages next to this index. Link them first so they are easy to find.
    pages = [p for p in sorted(folder.glob("*.html")) if p.name != "index.html"]
    if pages:
        rows.append('<h2>Interactive pages</h2>')
        rows.append('<ul>')
        for page in pages:
            rows.append(
                f'<li><a href="{html.escape(page.name)}">'
                f'<span class="pg" aria-hidden="true">🌐</span>'
                f'{html.escape(pretty(page.stem))}</a></li>'
            )
        rows.append('</ul>')

    for key in sorted(groups, key=lambda k: (k != "", k)):
        if key:
            rows.append(f'<h2>{html.escape(key.capitalize())}</h2>')
        rows.append("<ul>")
        for nb in groups[key]:
            label = pretty(nb.stem)
            rows.append(
                f'<li><a href="{href(nb)}">'
                f'<img src="{BADGE}" alt="Open In Colab" height="20"> '
                f"{html.escape(label)}</a></li>"
            )
        rows.append("</ul>")

    body = "\n".join(rows)
    return f"""<!doctype html>
<!-- generated-by: make_index.py -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif;
         background: #0f172a; color: #e2e8f0; margin: 0; padding: 32px 16px 48px; }}
  main {{ max-width: 720px; margin: 0 auto; }}
  h1 {{ font-size: clamp(1.4rem, 3vw, 2rem); margin: 0 0 6px; }}
  p.sub {{ color: #94a3b8; margin: 0 0 24px; }}
  h2 {{ font-size: 1.05rem; color: #7dd3fc; margin: 24px 0 8px; }}
  ul {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }}
  li a {{ display: flex; align-items: center; gap: 10px; text-decoration: none;
          color: #e2e8f0; background: #1e293b; border: 1px solid #334155;
          border-radius: 12px; padding: 12px 14px; }}
  li a:hover {{ border-color: #22d3ee; }}
  li a img {{ flex: 0 0 auto; }}
  li a .pg {{ flex: 0 0 auto; width: 20px; text-align: center; }}
</style>
</head>
<body>
<main>
<h1>{html.escape(title)}</h1>
<p class="sub">Click a lesson, then use <b>Copy to Drive</b> in Colab to edit your own copy.</p>
{body}
</main>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    title = argv[2]
    out = folder / "index.html"
    if out.exists() and "generated-by: make_index.py" not in out.read_text(encoding="utf-8") and "--force" not in argv:
        print(f"refusing to overwrite hand-written {out} (pass --force)", file=sys.stderr)
        return 1
    out.write_text(render(folder, title), encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
