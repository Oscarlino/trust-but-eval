"""Check that no Markdown page grows past its word limit.

Run:  python3 .github/check_length.py     (standard library only)
Before you raise a limit, look for text that another page already has.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = 900
LIMITS = {
    "docs/03-methodology.md": 2000,
    "docs/06-gate.md": 1850,
    "docs/09-sources.md": 1400,  # grows with each source
    "docs/05-criteria.md": 1100,
}


def main():
    pages = sorted(ROOT.glob("*.md")) + sorted(ROOT.glob("docs/*.md"))
    pages += sorted(ROOT.glob("examples/**/*.md"))
    pages += sorted(ROOT.glob("templates/*.md"))
    too_long = 0
    for page in pages:
        name = page.relative_to(ROOT).as_posix()
        words = len(page.read_text(encoding="utf-8").split())
        limit = LIMITS.get(name, DEFAULT)
        if words > limit:
            too_long += 1
            print(f"{name}: {words} words, limit {limit}")
    print(f"{len(pages)} pages checked, {too_long} too long")
    sys.exit(1 if too_long else 0)


if __name__ == "__main__":
    main()
