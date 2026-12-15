"""Quarto post-render step: keep the old MkDocs URLs working.

The site moved from MkDocs (pretty URLs such as /methodology/) to Quarto
(/methodology.html). Links in notebooks, slides and earlier READMEs still use
the old paths, so write a small redirect page at each one. The #anchor is kept.
"""
import os
from pathlib import Path

OLD_TO_NEW = {
    "installation": "installation.html",
    "methodology": "methodology.html",
    "parameters": "parameters.html",
    "outputs": "outputs.html",
    "your-survey": "your-survey.html",
    "references": "references.html",
    "api": "reference/index.html",
    "tutorials/usage-examples": "tutorials/spatial-anonymization-quickstart.html",
    "tutorials/your-survey-template": "tutorials/your-survey-template.html",
    "tutorials/downloading-geospatial-inputs": "tutorials/downloading-geospatial-inputs.html",
}

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Redirecting…</title>
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}" + location.hash);</script>
</head><body><p>This page has moved to <a href="{target}">{target}</a>.</p></body></html>
"""

out = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
for old, new in OLD_TO_NEW.items():
    depth = old.count("/") + 1
    target = "../" * depth + new
    page = out / old / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(TEMPLATE.format(target=target))

# Pages that were merged into another page: redirect to the section that replaced them.
MERGED = {
    "dhs-comparison.html": "methodology.html#comparison-with-the-dhs-procedure",
    # The old Quickstart notebook and demo-kit page now point to the new Quickstart
    "tutorials/usage-examples.html": "spatial-anonymization-quickstart.html",
    "demo.html": "tutorials/spatial-anonymization-quickstart.html",
    # The Quickstart notebook was renamed from interactive_demo.ipynb
    "tutorials/interactive-demo.html": "spatial-anonymization-quickstart.html",
}
for old, new in MERGED.items():
    (out / old).write_text(
        TEMPLATE.format(target=new).replace(' + location.hash', '')
    )
