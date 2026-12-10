#!/usr/bin/env python3
"""Check dependencies.json against the skills and against the copies embedded in the installers.

- The `requires` of every skill listed under `skills` equals the other published skills its shipped files
  reference: by relative path (`../name/...`) in Markdown, YAML and Python files, and at run time in Python
  as a path built from the script's location (`Path(__file__).resolve().parents[2] / "name"`), so
  installing a subset never breaks a link. (That every shipped skill is listed is check-skills.py's job.)
- Every third-party skill a published skill names (as `name` in backticks or as a path as above) is
  declared for it under `required_by` or `optional_for`, and every declaration is still referenced.
- install.sh embeds the data as lines and install.ps1 embeds the JSON; both must match dependencies.json.

`--fix` rewrites `requires`, both embedded copies and the JSON layout instead of reporting differences.
Third-party declarations are never rewritten: whether a dependency is required is a decision.
"""

import json
import re
import subprocess
import sys

from repo import ROOT, load_dependencies, shipped_files

OWNER_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PATH_REFERENCE = re.compile(r"(?<![\w.-])((?:\.\./)+)([A-Za-z0-9][A-Za-z0-9._-]*)")
# `parents[N]` (or `.parent` repeated) on the script's own path, then string path segments joined with `/`.
PYTHON_REFERENCE = re.compile(
    r"__file__\)(?:\.resolve\(\)|\.absolute\(\))?"
    r"(?:\.parents\[(\d+)\]|((?:\.parent)+))"
    r"((?:\s*/\s*[\"'][^\"'\n]+[\"'])+)"
)
PYTHON_SEGMENT = re.compile(r"[\"']([^\"'\n]+)[\"']")
SCANNED = (".md", ".yaml", ".yml", ".py")
SH_BEGIN, SH_END = "# BEGIN GENERATED DATA", "# END GENERATED DATA"
PS_BEGIN, PS_END = "# BEGIN GENERATED DATA", "# END GENERATED DATA"


def render_json(data):
    """The canonical layout of dependencies.json: one line per skill, one block per dependency."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    lines = ["{", f'  "repository": {dump(data["repository"])},', '  "skills": {']
    names = list(data["skills"])
    for index, name in enumerate(names):
        comma = "," if index < len(names) - 1 else ""
        lines.append(f'    {dump(name)}: {{ "requires": {dump(data["skills"][name]["requires"])} }}{comma}')
    lines += ["  },", '  "dependencies": [']
    for index, entry in enumerate(data["dependencies"]):
        fields = [f'      {dump(key)}: {dump(entry[key])}' for key in ("name", "repo", "path", "required_by", "optional_for")]
        lines += ["    {", ",\n".join(fields), "    }" + ("," if index < len(data["dependencies"]) - 1 else "")]
    lines += ["  ]", "}"]
    return "\n".join(lines) + "\n"


def data_lines(data):
    """The line format install.sh reads; its python3 reader prints exactly this from dependencies.json."""
    csv = lambda values: ",".join(values) or "-"
    lines = [f"repo {data['repository']}"]
    lines += [f"skill {name} {csv(entry['requires'])}" for name, entry in data["skills"].items()]
    lines += [
        f"dep {entry['name']} {entry['repo']} {entry['path']} {csv(entry['required_by'])} {csv(entry['optional_for'])}"
        for entry in data["dependencies"]
    ]
    return lines


def schema_problems(data):
    problems = []
    own = data.get("skills", {})
    if not OWNER_REPO.match(str(data.get("repository", ""))):
        problems.append("`repository` must be owner/name")
    for name, entry in own.items():
        if not SKILL_NAME.match(name):
            problems.append(f"skills.{name}: not a valid skill name")
        for other in entry.get("requires", []):
            if other not in own or other == name:
                problems.append(f"skills.{name}.requires: `{other}` is not another published skill")
    seen = set()
    for entry in data.get("dependencies", []):
        name = entry.get("name", "")
        if not SKILL_NAME.match(name) or name in seen or name in own:
            problems.append(f"dependencies: `{name}` must be a unique skill name that is not one of ours")
        seen.add(name)
        if not OWNER_REPO.match(str(entry.get("repo", ""))):
            problems.append(f"dependencies.{name}.repo must be owner/name")
        path = str(entry.get("path", ""))
        if not path or path.startswith("/") or ".." in path.split("/") or " " in path:
            problems.append(f"dependencies.{name}.path must be a relative path inside the repository (`.` for its root)")
        users = entry.get("required_by", []) + entry.get("optional_for", [])
        if not users:
            problems.append(f"dependencies.{name}: no skill uses it; remove it")
        if len(set(users)) != len(users):
            problems.append(f"dependencies.{name}: a skill is listed twice")
        for user in users:
            if user not in own:
                problems.append(f"dependencies.{name}: `{user}` is not a published skill")
    return problems


def python_landings(text, folder):
    """Yield the repository paths (as lists of parts) that `Path(__file__)...parents[N] / "a" / "b"` reaches."""
    for match in PYTHON_REFERENCE.finditer(text):
        # parents[0] and .parent are the script's folder; each further level drops one more part.
        up = int(match.group(1)) if match.group(1) is not None else match.group(2).count(".parent") - 1
        if up >= len(folder):
            continue
        segments = [part for segment in PYTHON_SEGMENT.findall(match.group(3)) for part in segment.split("/") if part]
        landing = folder[: len(folder) - up]
        for part in segments:
            landing = landing[:-1] if part == ".." else landing + [part]
        yield landing


def references(data):
    """Map each published skill to the published skills and third-party skills its files reference."""
    own, third_party = set(data["skills"]), {entry["name"] for entry in data["dependencies"]}
    requires = {name: set() for name in own}
    mentions = {name: set() for name in own}
    for path in shipped_files("skills"):
        parts = path.split("/")
        if len(parts) < 3 or parts[1] not in own or not path.endswith(SCANNED):
            continue
        skill, folder = parts[1], parts[:-1]
        text = (ROOT / path).read_text(encoding="utf-8")
        landings = []
        for match in PATH_REFERENCE.finditer(text):
            up = match.group(1).count("../")
            if up <= len(folder):
                landings.append(folder[: len(folder) - up] + [match.group(2)])
        if path.endswith(".py"):
            landings += python_landings(text, folder)
        for landing in landings:
            if len(landing) < 2 or landing[0] != "skills" or landing[1] == skill:
                continue
            if landing[1] in own:
                requires[skill].add(landing[1])
            elif landing[1] in third_party:
                mentions[skill].add(landing[1])
        for name in third_party:
            if f"`{name}`" in text:
                mentions[skill].add(name)
    return requires, mentions


def replace_block(text, begin, end, body, label):
    start, stop = text.find(begin), text.find(end)
    if start < 0 or stop < start:
        raise SystemExit(f"{label}: markers `{begin}` / `{end}` not found")
    head = text[: text.index("\n", start) + 1]
    return head + body + text[stop:]


def sh_block(data):
    return "EMBEDDED_DATA='\n" + "\n".join(data_lines(data)) + "\n'\n"


def ps_block(data):
    return "$EmbeddedData = @'\n" + render_json(data) + "'@\n"


def embedded(text, begin, end):
    start, stop = text.find(begin), text.find(end)
    return None if start < 0 or stop < start else text[text.index("\n", start) + 1 : stop]


def main():
    fix = "--fix" in sys.argv[1:]
    data = load_dependencies()
    problems = schema_problems(data)
    if problems:
        for problem in problems:
            print(f"dependencies.json: {problem}", file=sys.stderr)
        return 1

    requires, mentions = references(data)
    for name in data["skills"]:
        found = sorted(requires[name])
        if data["skills"][name]["requires"] != found:
            if fix:
                data["skills"][name]["requires"] = found
            else:
                problems.append(f"skills.{name}.requires is {data['skills'][name]['requires']}; its files reference {found}")
    declared = {name: set() for name in data["skills"]}
    for entry in data["dependencies"]:
        for user in entry["required_by"] + entry["optional_for"]:
            declared[user].add(entry["name"])
            if entry["name"] not in mentions[user]:
                problems.append(f"dependencies.{entry['name']}: `{user}` no longer references it")
    for name, found in mentions.items():
        for missing in sorted(found - declared[name]):
            problems.append(f"skills/{name} references `{missing}` but dependencies.json does not declare it for {name}")

    sh_path, ps_path, json_path = ROOT / "install.sh", ROOT / "install.ps1", ROOT / "dependencies.json"
    sh_text, ps_text = sh_path.read_text(encoding="utf-8"), ps_path.read_text(encoding="utf-8")
    if fix:
        json_path.write_text(render_json(data), encoding="utf-8")
        sh_path.write_text(replace_block(sh_text, SH_BEGIN, SH_END, sh_block(data), "install.sh"), encoding="utf-8")
        ps_path.write_text(replace_block(ps_text, PS_BEGIN, PS_END, ps_block(data), "install.ps1"), encoding="utf-8")
    else:
        if embedded(sh_text, SH_BEGIN, SH_END) != sh_block(data):
            problems.append("install.sh: embedded data differs from dependencies.json; run scripts/check-dependencies.py --fix")
        ps_data = embedded(ps_text, PS_BEGIN, PS_END)
        if ps_data is None or not ps_data.startswith("$EmbeddedData = @'\n") or not ps_data.endswith("'@\n"):
            problems.append("install.ps1: embedded data block not found")
        elif json.loads(ps_data[len("$EmbeddedData = @'\n") : -len("'@\n")]) != data:
            problems.append("install.ps1: embedded data differs from dependencies.json; run scripts/check-dependencies.py --fix")
        # The installer's own python3 reader must agree with the line format checked above.
        reader = subprocess.run(["sh", str(sh_path), "--print-data"], capture_output=True, text=True)
        if reader.returncode != 0 or reader.stdout.splitlines() != data_lines(data):
            problems.append(f"install.sh --print-data does not reproduce dependencies.json: {reader.stderr.strip()}")

    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"check-dependencies: {len(data['skills'])} skills and {len(data['dependencies'])} third-party "
          f"dependencies agree with the skill files and both installers{' (fixed)' if fix else ''}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
