"""Helpers shared by the repository checks: which files the repository ships and how to read them.

Only the standard library is used, so the checks run on any Python 3.9+ without installing anything.
"""

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")
LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")


def shipped_files(*paths):
    """Tracked files plus untracked files that .gitignore lets in: what committing the working tree would ship."""
    command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *paths]
    output = subprocess.run(command, cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    return sorted({path for path in output.split("\0") if path and (ROOT / path).is_file()})


def load_dependencies():
    return json.loads((ROOT / "dependencies.json").read_text(encoding="utf-8"))


def prose_lines(text):
    """Yield (line number, line) for markdown lines outside fenced code blocks, with inline code removed."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = None
            continue
        if marker:
            fence = marker.group(1)
            continue
        yield number, INLINE_CODE.sub("", line)


def markdown_links(text):
    """Yield (line number, target) for every inline link, image and reference definition outside code."""
    for number, line in prose_lines(text):
        for pattern in (LINK, REFERENCE):
            for match in pattern.finditer(line):
                target = match.group(1)
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1]
                yield number, target


def is_external(target):
    return bool(re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target)) or target.startswith("//")
