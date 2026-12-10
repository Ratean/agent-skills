#!/usr/bin/env python3
"""Check that every shipped skill folder has a SKILL.md with valid frontmatter.

Rules (Agent Skills format): the file starts with a `---` frontmatter block; `name` is 1-64 lowercase
letters, digits and single hyphens and equals the folder name; `description` is non-empty and at most
1024 characters. Every skill listed in dependencies.json must be shipped, and every shipped skill listed.
"""

import json
import re
import sys

from repo import ROOT, load_dependencies, shipped_files

NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
KEY = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*?))?\s*$")


def scalar(value):
    """Decode a one-line YAML scalar: plain, 'single-quoted' or "double-quoted"."""
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except ValueError:
            return value[1:-1]
    return value


# A skill's version is two numbers: the major part changes when existing use breaks, the minor part otherwise.
VERSION = re.compile(r'^metadata:[ \t]*\n(?:[ \t]+.*\n)*?[ \t]+version:[ \t]*["\']?\d+\.\d+["\']?[ \t]*$', re.M)


def frontmatter(text):
    """Return the top-level keys of the frontmatter block, or raise ValueError."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("does not start with a `---` frontmatter block")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise ValueError("frontmatter block is not closed with `---`") from None
    fields, body, index = {}, lines[1:end], 0
    while index < len(body):
        line = body[index]
        index += 1
        if not line.strip() or line.lstrip().startswith("#") or line[0] in " \t":
            continue
        match = KEY.match(line)
        if not match:
            raise ValueError(f"frontmatter line {index + 1} is not `key: value`: {line!r}")
        key, value = match.group(1), match.group(2) or ""
        if key in fields:
            raise ValueError(f"frontmatter key `{key}` appears twice")
        if value[:1] in (">", "|"):
            block = []
            while index < len(body) and (not body[index].strip() or body[index][0] in " \t"):
                block.append(body[index].strip())
                index += 1
            value = (" " if value[0] == ">" else "\n").join(part for part in block if part)
        else:
            value = scalar(value)
        fields[key] = value
    return fields


def main():
    data = load_dependencies()
    listed = set(data["skills"])
    problems = []
    shipped = shipped_files("skills")
    folders = sorted({path.split("/")[1] for path in shipped if path.count("/") >= 2})
    for folder in folders:
        path = f"skills/{folder}/SKILL.md"
        if path not in shipped:
            problems.append(f"{path}: missing; every skill folder needs a SKILL.md")
            continue
        try:
            fields = frontmatter((ROOT / path).read_text(encoding="utf-8"))
        except (UnicodeDecodeError, ValueError) as error:
            problems.append(f"{path}: {error}")
            continue
        name, description = fields.get("name", ""), fields.get("description", "")
        if name != folder:
            problems.append(f"{path}: name `{name}` must equal the folder name `{folder}`")
        if not NAME.match(name) or len(name) > 64:
            problems.append(f"{path}: name `{name}` must be 1-64 lowercase letters, digits and single hyphens")
        if not description.strip():
            problems.append(f"{path}: description is missing or empty")
        elif len(description) > 1024:
            problems.append(f"{path}: description has {len(description)} characters; the limit is 1024")
        version = VERSION.search((ROOT / path).read_text(encoding="utf-8").split("\n---", 1)[0])
        if not version:
            problems.append(f'{path}: add `metadata:` with `version: "MAJOR.MINOR"`, such as "1.0"')
        if folder not in listed:
            problems.append(f"skills/{folder}: shipped but not listed under `skills` in dependencies.json")
    for name in sorted(listed - set(folders)):
        problems.append(f"skills/{name}: listed in dependencies.json but not shipped; check .gitignore")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"check-skills: {len(folders)} skills have valid SKILL.md frontmatter.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
