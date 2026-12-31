"""Check that the interactive map lists the same sources as docs/10-sources.md.

Run:  python3 .github/check_map.py     (standard library only)
Compares the links and the *to verify* mark of each entry, section by section.
Descriptions are not compared.
"""

import json
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
LINK = re.compile(r"\*\*\[[^\]]+\]\((https?://[^)\s]+)\)\*\*")


def page_entries():
    """{(section, links): to verify} for each entry of 10-sources.md."""
    entries, section = {}, None
    for line in (DOCS / "10-sources.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        elif line.startswith("- **["):
            entries[section, tuple(LINK.findall(line))] = "*to verify*" in line
    return entries


def map_entries():
    """The same for each station of the map."""
    text = (DOCS / "10bis-sources-map.html").read_text(encoding="utf-8")
    start = text.index("const LINES = ") + len("const LINES = ")
    lines, _ = json.JSONDecoder().raw_decode(text, start)
    return {
        (line["name"], tuple(url for _, url in stop["links"])): stop["verify"]
        for line in lines
        for stop in line["stops"]
    }


def main():
    page, on_map = page_entries(), map_entries()
    problems = []
    for key in page.keys() | on_map.keys():
        name = f"{key[0]}: {' '.join(key[1])}"
        if key not in on_map:
            problems.append(f"missing from the map: {name}")
        elif key not in page:
            problems.append(f"missing from 10-sources.md: {name}")
        elif page[key] != on_map[key]:
            problems.append(f"different *to verify* mark: {name}")
    print("\n".join(sorted(problems)))
    print(f"{len(page)} sources checked, {len(problems)} differences")
    sys.exit(1 if problems or not page else 0)


if __name__ == "__main__":
    main()
