"""
Fail if a notebook's saved outputs could expose confidential data.

Every notebook in notebooks/ must declare what its saved outputs show, in its
metadata:

    "spatial_anonymization": {"outputs": "synthetic" | "public" | "none"}

- "synthetic": outputs come only from synthetic data (e.g. the sample data).
- "public":    outputs come only from public data (e.g. downloaded boundaries).
- "none":      the notebook runs on confidential data, so it must have NO outputs.

In every notebook, outputs must not contain local user paths.

Run before building the docs:
    python scripts/check_notebook_outputs.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWED = {"synthetic", "public", "none"}
LOCAL_PATH = re.compile(r"(/Users/|/home/|[A-Za-z]:\\Users\\|OneDrive|CloudStorage)")


def output_text(output: dict) -> str:
    parts = ["".join(output.get("text", ""))]
    for kind, value in output.get("data", {}).items():
        if kind.startswith("text/") or kind.endswith("json"):
            parts.append(value if isinstance(value, str) else "".join(value) if isinstance(value, list) else json.dumps(value))
    return "\n".join(parts)


def check(path: Path) -> list[str]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    declared = nb.get("metadata", {}).get("spatial_anonymization", {}).get("outputs")
    problems = []
    if declared not in ALLOWED:
        problems.append(
            f"missing or invalid metadata spatial_anonymization.outputs "
            f"(got {declared!r}; use one of {sorted(ALLOWED)})"
        )
    for i, cell in enumerate(nb.get("cells", [])):
        outputs = cell.get("outputs", [])
        if declared == "none" and outputs:
            problems.append(f"cell {i}: has saved outputs, but the notebook is declared 'none'")
        for out in outputs:
            match = LOCAL_PATH.search(output_text(out))
            if match:
                problems.append(f"cell {i}: output contains a local path ({match.group(0)!r})")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    failed = False
    for path in sorted((root / "notebooks").glob("*.ipynb")):
        problems = check(path)
        status = "FAIL" if problems else "ok"
        print(f"[{status}] {path.relative_to(root)}")
        for problem in problems:
            print(f"    - {problem}")
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
