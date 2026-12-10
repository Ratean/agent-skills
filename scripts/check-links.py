#!/usr/bin/env python3
"""Check that relative markdown links in the shipped skill files and README.md resolve.

A link must point to a shipped file or folder, and a `#fragment` on a markdown target must name one
of its headings or explicit anchors. Links into a third-party skill declared in dependencies.json are
accepted unchecked: that skill is installed from its own source. Links inside code are ignored.
"""

import re
import sys
import unicodedata
from pathlib import PurePosixPath
from urllib.parse import unquote

from repo import ROOT, is_external, load_dependencies, markdown_links, prose_lines, shipped_files

HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")
EXPLICIT = re.compile(r"""<a\s[^>]*(?:id|name)\s*=\s*["']([^"']+)["']|\{#([A-Za-z0-9_-]+)\}""")


def slug(heading):
    """GitHub's heading anchor: lowercase, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"<[^>]+>", "", heading)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").strip().lower()
    kept = "".join(char for char in text if char in " -_" or unicodedata.category(char)[0] in "LNM")
    return kept.replace(" ", "-")


def anchors(text):
    found, seen = set(), {}
    for _, line in prose_lines(text):
        for match in EXPLICIT.finditer(line):
            found.add(match.group(1) or match.group(2))
        heading = HEADING.match(line)
        if heading:
            base = slug(heading.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
    return found


def main():
    data = load_dependencies()
    third_party = {entry["name"] for entry in data["dependencies"]}
    shipped = set(shipped_files())
    folders = {str(parent) for path in shipped for parent in PurePosixPath(path).parents}
    cache, problems, checked = {}, [], 0
    for path in sorted(p for p in shipped if p.endswith(".md") and (p.startswith("skills/") or p == "README.md")):
        text = (ROOT / path).read_text(encoding="utf-8")
        for number, raw in markdown_links(text):
            if is_external(raw) or raw.startswith("#") and not raw[1:]:
                continue
            target, _, fragment = raw.partition("#")
            target = unquote(target)
            if not target:
                resolved = path
            else:
                if target.startswith("/"):
                    problems.append(f"{path}:{number}: absolute link `{raw}`; use a relative path")
                    continue
                parts = []
                for part in (PurePosixPath(path).parent / target).parts:
                    if part == "..":
                        if not parts:
                            break
                        parts.pop()
                    elif part != ".":
                        parts.append(part)
                else:
                    resolved = "/".join(parts)
                    if len(parts) >= 2 and parts[0] == "skills" and parts[1] in third_party:
                        continue
                    if resolved not in shipped and resolved not in folders:
                        problems.append(f"{path}:{number}: `{raw}` does not resolve to a shipped file")
                        continue
                    checked += 1
                    if fragment and resolved.endswith(".md"):
                        if resolved not in cache:
                            cache[resolved] = anchors((ROOT / resolved).read_text(encoding="utf-8"))
                        if unquote(fragment) not in cache[resolved]:
                            problems.append(f"{path}:{number}: `{raw}`: no heading or anchor `#{fragment}` in {resolved}")
                    continue
                problems.append(f"{path}:{number}: `{raw}` points outside the repository")
                continue
            checked += 1
            if fragment:
                if resolved not in cache:
                    cache[resolved] = anchors(text)
                if unquote(fragment) not in cache[resolved]:
                    problems.append(f"{path}:{number}: `{raw}`: no heading or anchor `#{fragment}` in this file")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"check-links: {len(problems)} broken link(s).", file=sys.stderr)
        return 1
    print(f"check-links: {checked} relative links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
