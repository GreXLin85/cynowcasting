"""Builds research/README.md from the cards' front matter.

Usage: python3 research/build_index.py   (after adding a card)
"""
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
SECTIONS = [("papers", "Papers"), ("libraries", "Libraries and models"),
            ("datasets", "Datasets and sources"), ("projects", "Similar products and projects"), ("ux", "UI/UX")]
STARS = {"3": "★★★", "2": "★★", "1": "★"}


def fm(text: str) -> dict:
    m = re.search(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.split("#")[0].strip().strip('"')
    return out


def tldr(text: str) -> str:
    m = re.search(r"## TL;DR\n(.*?)(\n## |\Z)", text, re.S)
    if not m:
        return ""
    first = next((l for l in m.group(1).splitlines() if l.strip().startswith("-")), "")
    s = first.lstrip("- ").replace("|", "/").replace("**", "").strip()
    if len(s) <= 90:
        return s
    return s[:90].rsplit(" ", 1)[0] + "…"


tags = defaultdict(list)
parts = [
    "# Research cards",
    "",
    "Every source read for this project (paper, library, dataset, similar product, UI note) has a one-page card.",
    "**To see what was chosen and why, read the [research synthesis](synthesis.md) first.** This page is only the index.",
    "",
    "- Relevance: ★★★ used directly · ★★ alternative or comparison · ★ background. Each section shows the ★★★ cards; the rest are collapsed.",
    "- Search: `grep -ril \"<term>\" research/` or the [tag index](#tag-index) at the bottom.",
    "- New card: write it from [`_TEMPLATE.md`](_TEMPLATE.md), then run `python3 research/build_index.py`. Don't edit this file by hand.",
    "",
]


def table(rows):
    out = ["| Relevance | Card | Year | Summary |", "|---|---|---|---|"]
    for rel, p, f, s, folder in rows:
        t = f.get("title", p.stem)
        t = t if len(t) <= 70 else t[:70].rsplit(" ", 1)[0] + "…"
        out.append(f"| {STARS.get(rel, rel)} | [{t}]({folder}/{p.name}) | {f.get('year', '')} | {s} |")
    return out


for folder, title in SECTIONS:
    cards = []
    for p in sorted((ROOT / folder).glob("*.md")):
        t = p.read_text()
        f = fm(t)
        cards.append((f.get("relevance", "1") or "1", p, f, tldr(t), folder))
        for tg in re.findall(r"[\w\-\.]+", f.get("tags", "")):
            tags[tg.lower()].append(f"{folder}/{p.name}")
    cards.sort(key=lambda c: (-int(c[0]), c[1].name))
    top = [c for c in cards if c[0] == "3"]
    rest = [c for c in cards if c[0] != "3"]
    parts += [f"## {title} ({len(cards)})", ""]
    if top:
        parts += table(top) + [""]
    if rest:
        parts += ["<details>", f"<summary>Other {len(rest)} cards (★★ and ★)</summary>", ""] + table(rest) + ["", "</details>", ""]
parts += ["## Tag index", "", "<details>", "<summary>Cards by tag</summary>", ""]
for tg in sorted(tags):
    if len(tags[tg]) >= 2:
        links = ", ".join(f"[{x.split('/')[1][:-3]}]({x})" for x in tags[tg])
        parts.append(f"- **{tg}**: {links}")
parts += ["", "</details>"]
(ROOT / "README.md").write_text("\n".join(parts) + "\n")
print("README.md:", sum(1 for _ in ROOT.glob("*/*.md")), "cards")
