"""The building-block digest: what a plan needs from a recipe, without the recipe.

A plan names the elements a change needs — their kind, their place, the node it cites — and builds none of them.
It reads `digest/index.md`, picks the kinds it plans, and reads their digests: one file per recipe with the
recipe's opening sentence, the first sentence of each step and the templates it fills in, by path. The full
recipe, its rules checklist and the template's code stay where they are, for a decision the digest leaves open and
for the stage that writes the code.

Derived from the bundle's recipe nodes after they are written: same recipes, byte-identical digest. The files are
navigation, not OKF nodes — no frontmatter, never linted, never counted, wiped and rebuilt on every run.
"""

from __future__ import annotations

import re
from pathlib import Path

from .okf import RESERVED

DIGEST_DIR = "digest"

_STEPS = re.compile(r"^## Steps\n(.*?)(?=^## |\Z)", re.S | re.M)
_STEP = re.compile(r"^(\d+)\.\s+", re.M)
_TEMPLATE = re.compile(r"\(/(template/[a-z0-9-]+\.md)\)")
_ABBREVIATIONS = ("e.g.", "i.e.", "vs.", "etc.")
_CAP = 360


def _first_sentence(text: str) -> str:
    """The first sentence of <text> on one line, capped — a sentence ends at a full stop before a space or the end."""
    flat = " ".join(text.split())
    guarded = flat
    for abbreviation in _ABBREVIATIONS:
        guarded = guarded.replace(abbreviation, abbreviation.replace(".", "\0"))
    found = re.match(r"(.+?\.)(?:\s|$)", guarded)
    sentence = (found.group(1) if found else guarded).replace("\0", ".")
    return sentence if len(sentence) <= _CAP else sentence[:_CAP - 1].rstrip() + "…"


def _split(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    front = {}
    for line in head.splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            front[key.strip()] = value.strip().strip('"')
    return front, body


def _steps(body: str) -> list[str]:
    found = _STEPS.search(body)
    if not found:
        return []
    text = found.group(1).strip()
    starts = [m for m in _STEP.finditer(text)]
    steps = []
    for at, match in enumerate(starts):
        end = starts[at + 1].start() if at + 1 < len(starts) else len(text)
        steps.append(f"{match.group(1)}. {_first_sentence(text[match.end():end])}")
    return steps


def _lead(body: str) -> str:
    return _first_sentence(body.strip().split("\n\n", 1)[0])


def build(bundle: Path) -> dict[str, str]:
    """The digest files, bundle-relative path → content, from the recipe and template nodes in <bundle>."""
    recipes = sorted(p for p in (bundle / "recipe").glob("*.md") if p.name not in RESERVED)
    files: dict[str, str] = {}
    rows = []
    for path in recipes:
        front, body = _split(path.read_text(encoding="utf-8"))
        if front.get("review") == "superseded":
            continue
        steps = _steps(body)
        if not steps:
            continue                       # a router or a prose recipe: nothing to digest, the full node stays
        slug = path.stem
        title = front.get("title", slug)
        templates = list(dict.fromkeys(_TEMPLATE.findall(body)))
        lines = [f"# {title} — digest", "",
                 f"Node: `/recipe/{slug}.md` — cite it by that path; read it in full only for a decision this "
                 f"digest leaves open.", "", _lead(body), "", "## Steps (first sentence each)", "", *steps]
        if templates:
            lines += ["", "## Templates", ""]
            for template in templates:
                node = bundle / template
                if not node.is_file():
                    continue
                t_front, t_body = _split(node.read_text(encoding="utf-8"))
                folder = bundle / template[:-3]
                languages = sorted(p.relative_to(bundle).as_posix() for p in folder.glob("*.md")
                                   if p.name not in RESERVED) if folder.is_dir() else []
                code = f" — code: {', '.join(f'`/{lang}`' for lang in languages)}" if languages else ""
                lines.append(f"- `/{template}` {t_front.get('title', '')}: {_lead(t_body)}{code}")
        files[f"{DIGEST_DIR}/{slug}.md"] = "\n".join(lines).rstrip() + "\n"
        rows.append(f"- [{title}]({slug}.md) — {_lead(body)}")
    index = ["# Building-block digest", "",
             "What a plan needs from each recipe: its opening sentence, the first sentence of each step and the "
             "templates it fills in, by path. Pick the kinds the change needs and read their digests; open the full "
             "recipe only for a decision a digest leaves open. The templates' code is read by whoever writes the "
             "code, not by the plan. Derived from `recipe/` on every run.", "", *rows]
    files[f"{DIGEST_DIR}/index.md"] = "\n".join(index).rstrip() + "\n"
    return files


def write(bundle: Path) -> int:
    """Rebuild `digest/` in <bundle>; the number of files written."""
    target = bundle / DIGEST_DIR
    if target.exists():
        for old in target.glob("*.md"):
            old.unlink()
    files = build(bundle)
    for rel, content in files.items():
        (bundle / rel).parent.mkdir(parents=True, exist_ok=True)
        (bundle / rel).write_text(content, encoding="utf-8")
    return len(files)


if __name__ == "__main__":       # python -m dca_catalog.digest <bundle> — rebuild one bundle's digest alone
    import sys
    print(write(Path(sys.argv[1])))
