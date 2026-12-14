"""Quarto pre-render step: build site pages from Markdown kept elsewhere in the repo.

Each source keeps a single source of truth (shown on GitHub as-is); here its
leading "# Heading" becomes the page title. The generated files are gitignored.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {
    "demo.md": ROOT / "demo" / "README.md",
    "changelog.md": ROOT / "CHANGES.md",
}
for page, source in PAGES.items():
    first, rest = source.read_text(encoding="utf-8").split("\n", 1)
    assert first.startswith("# "), f"{source} must start with a '# Title' line"
    title = first[2:].strip().replace('"', '\\"')
    note = f"<!-- Generated from {source.relative_to(ROOT)} by docs/_sync_pages.py: edit that file. -->\n"
    (Path(__file__).parent / page).write_text(f'---\ntitle: "{title}"\n---\n\n{note}{rest}', encoding="utf-8")
