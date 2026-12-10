"""Build the HTML report of a code review from review.json and the code it points at.

The reviewer owns review.json: the verdict, the findings, and the places in the code each finding refers to.
This script validates it, takes the change facts and every code excerpt from Git, and writes review.html
beside it with the approved `review` shell. No excerpt is typed by hand, and nothing in the report is executed.
"""

import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spec-shell" / "scripts"))
import html_shell  # noqa: E402


# The document languages; build() sets them from the configuration (see spec-shell/configuration.md).
LANGUAGES = ("en",)
SECTIONS = ("main", "transactions", "unused", "tests", "design", "performance", "risks")
SEVERITIES = ("high", "medium", "low")
VERDICTS = ("changes", "comments", "clean")
CHECK_STATES = ("passed", "failed", "skipped")
DOD_STATES = ("met", "partial", "unmet", "unknown")
ENTRY_ID = re.compile(r"[A-Z]{1,4}-\d+")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
DECLARATION = re.compile(r"\b(?:class|interface|enum|record|object|fun)\b|\)\s*(?:throws [\w., ]+)?\{\s*$")
CONTROL_FLOW = re.compile(r"\W*(?:if|else|for|while|do|switch|when|try|catch|finally|synchronized)\b")
HUNK = re.compile(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
SCHEMA_STATES = ("new", "changed", "removed")
FLOW_KINDS = ("action", "request", "decision", "success", "failure", "retry")
CONTEXT = 5  # rows kept around the marked ones
GAP = 3  # excerpts of one file closer than this many rows become one
WHOLE_FILE = "-U1000000"
CONTENT = '\n    "use strict";\n\n    ui.review();\n  '


class ReportError(Exception):
    def __init__(self, problems):
        super().__init__("\n".join(problems))
        self.problems = problems


def has_fields(problems, where, value, required, optional=()):
    if not isinstance(value, dict):
        problems.append(f"{where}: expected an object")
        return False
    problems.extend(f"{where}: `{key}` is missing" for key in required if key not in value)
    problems.extend(f"{where}: unknown field `{key}`" for key in value if key not in required and key not in optional)
    return True


def is_text(value):
    if isinstance(value, dict):
        return set(value) == set(LANGUAGES) and all(
            isinstance(value[language], str) and bool(value[language].strip()) for language in LANGUAGES
        )
    return isinstance(value, str) and bool(value.strip())


def need_text(problems, where, value, optional=False):
    if not (value is None and optional) and not is_text(value):
        problems.append(f"{where}: expected non-empty text, or an object with non-empty {', '.join(f'`{lang}`' for lang in LANGUAGES)}")


def need_choice(problems, where, value, choices):
    if value not in choices:
        problems.append(f"{where}: expected one of {', '.join(choices)}")


def line_span(lines):
    """Return (first, last) for a line number or a [first, last] pair, or None when it is neither."""
    pair = [lines, lines] if isinstance(lines, int) and not isinstance(lines, bool) else lines
    valid = isinstance(pair, list) and len(pair) == 2 and all(isinstance(n, int) and not isinstance(n, bool) for n in pair)
    return tuple(pair) if valid and 1 <= pair[0] <= pair[1] else None


def expected_verdict(findings, dod):
    severities = {finding.get("severity") for finding in findings if isinstance(finding, dict)}
    states = {item.get("state") for item in dod if isinstance(item, dict)}
    if "high" in severities or "unmet" in states:
        return "changes"
    return "comments" if severities & {"medium", "low"} or states & {"partial", "unknown"} else "clean"


def validate(review):
    """Return every problem of a review.json value; an empty list means the report can be built."""
    problems = []
    required = ("id", "title", "summary", "reviewed", "change", "verdict", "conclusion", "findings")
    if not has_fields(problems, "review", review, required, ("spec", "checks", "unchecked", "dod", "database")):
        return problems
    for field in ("title", "summary", "conclusion"):
        need_text(problems, field, review.get(field))
    titles = review.get("title")
    if any("\n" in text for text in (titles.values() if isinstance(titles, dict) else [titles]) if isinstance(text, str)):
        problems.append("title: expected one line")
    if not is_text(review.get("id")) or isinstance(review.get("id"), dict):
        problems.append("id: expected a non-empty string")
    if not isinstance(review.get("reviewed"), str) or not DATE.fullmatch(review["reviewed"]):
        problems.append("reviewed: expected a date as YYYY-MM-DD")
    if "spec" in review and not isinstance(review["spec"], str):
        problems.append("spec: expected a path string")
    change = review.get("change")
    if has_fields(problems, "change", change, ("base",), ("head",)):
        for field in change:
            if not isinstance(change[field], str) or not change[field].strip() or change[field].startswith("-"):
                problems.append(f"change.{field}: expected a Git revision name")

    for index, check in enumerate(as_list(problems, "checks", review.get("checks", [])), 1):
        where = f"checks[{index}]"
        if has_fields(problems, where, check, ("name", "state"), ("note",)):
            need_text(problems, f"{where}.name", check.get("name"))
            need_choice(problems, f"{where}.state", check.get("state"), CHECK_STATES)
            need_text(problems, f"{where}.note", check.get("note"), optional=True)
    for index, text in enumerate(as_list(problems, "unchecked", review.get("unchecked", [])), 1):
        need_text(problems, f"unchecked[{index}]", text)

    if "database" in review:
        validate_database(problems, review["database"])

    findings = as_list(problems, "findings", review.get("findings"))
    dod = as_list(problems, "dod", review.get("dod", []))
    seen = set()
    for index, finding in enumerate(findings, 1):
        validate_finding(problems, entry_name(finding, f"findings[{index}]"), finding, seen)
    known = {finding["id"] for finding in findings if isinstance(finding, dict) and isinstance(finding.get("id"), str)}
    for index, item in enumerate(dod, 1):
        where = entry_name(item, f"dod[{index}]")
        if not has_fields(problems, where, item, ("id", "state", "text", "evidence"), ("findings",)):
            continue
        need_id(problems, where, item.get("id"), seen)
        need_choice(problems, f"{where}.state", item.get("state"), DOD_STATES)
        need_text(problems, f"{where}.text", item.get("text"))
        need_text(problems, f"{where}.evidence", item.get("evidence"))
        for target in as_list(problems, f"{where}.findings", item.get("findings", [])):
            if target not in known:
                problems.append(f"{where}.findings: `{target}` is not a finding of this review")

    need_choice(problems, "verdict", review.get("verdict"), VERDICTS)
    expected = expected_verdict(findings, dod)
    if review.get("verdict") in VERDICTS and review["verdict"] != expected:
        problems.append(f"verdict: the findings and Definition of Done states give `{expected}`, not `{review['verdict']}`")
    return problems


def validate_database(problems, database):
    """Check the optional schema view: an ERD in the shell's erdExplorer shape and the SQL shown beneath it."""
    if not has_fields(problems, "database", database, ("erd",), ("title", "lead", "sql", "notes", "flows")):
        return
    for field in ("title", "lead", "notes"):
        need_text(problems, f"database.{field}", database.get(field), optional=True)
    erd = database.get("erd")
    if has_fields(problems, "database.erd", erd, ("title", "width", "height", "tables"),
                  ("id", "caption", "selected", "relations", "fieldRefs")):
        for field in ("width", "height"):
            if not isinstance(erd.get(field), int) or isinstance(erd.get(field), bool) or erd[field] <= 0:
                problems.append(f"database.erd.{field}: expected a positive integer")
        tables = as_list(problems, "database.erd.tables", erd.get("tables"))
        for index, table in enumerate(tables, 1):
            where = f"database.erd.tables[{index}]"
            if has_fields(problems, where, table, ("id", "name", "x", "y", "width", "fields"),
                          ("status", "tone", "state", "about", "constraints", "refs")):
                if "state" in table:
                    need_choice(problems, f"{where}.state", table["state"], SCHEMA_STATES)
                for number, field in enumerate(as_list(problems, f"{where}.fields", table.get("fields")), 1):
                    if not isinstance(field, list) or not 4 <= len(field) <= 6 or not isinstance(field[2], list):
                        problems.append(f"{where}.fields[{number}]: expected [column, type, keys, about, refs?, state?]")
                    elif len(field) == 6 and field[5] is not None:
                        need_choice(problems, f"{where}.fields[{number}].state", field[5], SCHEMA_STATES)
        for index, relation in enumerate(as_list(problems, "database.erd.relations", erd.get("relations", [])), 1):
            where = f"database.erd.relations[{index}]"
            if has_fields(problems, where, relation, ("id", "pairs", "line", "ends"),
                          ("name", "title", "summary", "about", "refs", "state", "label", "labelAt")) and "state" in relation:
                need_choice(problems, f"{where}.state", relation["state"], SCHEMA_STATES)
    for index, flow in enumerate(as_list(problems, "database.flows", database.get("flows", [])), 1):
        where = f"database.flows[{index}]"
        if not has_fields(problems, where, flow, ("id", "name", "height", "nodes", "edges"), ("caption",)):
            continue
        need_text(problems, f"{where}.name", flow.get("name"))
        need_text(problems, f"{where}.caption", flow.get("caption"), optional=True)
        if not isinstance(flow.get("height"), int) or isinstance(flow.get("height"), bool) or flow["height"] <= 0:
            problems.append(f"{where}.height: expected a positive integer")
        nodes = as_list(problems, f"{where}.nodes", flow.get("nodes"))
        ids = set()
        for number, node in enumerate(nodes, 1):
            spot = f"{where}.nodes[{number}]"
            if has_fields(problems, spot, node, ("id", "col", "y", "kind", "title"), ("hint", "body", "refs")):
                ids.add(node.get("id"))
                need_choice(problems, f"{spot}.col", node.get("col"), (0, 1, 2))
                need_choice(problems, f"{spot}.kind", node.get("kind"), FLOW_KINDS)
                need_text(problems, f"{spot}.title", node.get("title"))
        for number, edge in enumerate(as_list(problems, f"{where}.edges", flow.get("edges")), 1):
            spot = f"{where}.edges[{number}]"
            if not isinstance(edge, list) or not 2 <= len(edge) <= 6 or not all(isinstance(end, str) for end in edge[:2]):
                problems.append(f"{spot}: expected [from, to, label?, tone?, corners?, labelAt?]")
            elif any(end.split(".")[0] not in ids or "." not in end for end in edge[:2]):
                problems.append(f"{spot}: both ends must be `node.side` of nodes in this flow")
    for index, script in enumerate(as_list(problems, "database.sql", database.get("sql", [])), 1):
        where = f"database.sql[{index}]"
        if has_fields(problems, where, script, ("name", "text"), ("about",)):
            need_text(problems, f"{where}.name", script.get("name"))
            need_text(problems, f"{where}.about", script.get("about"), optional=True)
            if not isinstance(script.get("text"), str) or not script["text"].strip():
                problems.append(f"{where}.text: expected the SQL text")


def entry_name(entry, position):
    """Name an entry by its id in problem messages, or by its position while the id is unusable."""
    entry_id = entry.get("id") if isinstance(entry, dict) else None
    return entry_id if isinstance(entry_id, str) and ENTRY_ID.fullmatch(entry_id) else position


def as_list(problems, where, value):
    if isinstance(value, list):
        return value
    problems.append(f"{where}: expected a list")
    return []


def need_id(problems, where, value, seen):
    if not isinstance(value, str) or not ENTRY_ID.fullmatch(value):
        problems.append(f"{where}: `id` must look like F-01, R-01 or AC-01")
    elif value in seen:
        problems.append(f"{where}: the id is used twice")
    else:
        seen.add(value)


def validate_finding(problems, where, finding, seen):
    required = ("id", "section", "severity", "title", "problem")
    if not has_fields(problems, where, finding, required, ("impact", "fix", "rule", "at", "suggestion")):
        return
    need_id(problems, where, finding.get("id"), seen)
    need_choice(problems, f"{where}.section", finding.get("section"), SECTIONS)
    if finding.get("section") == "risks":
        if finding.get("severity") != "risk":
            problems.append(f"{where}.severity: an entry of the `risks` section has severity `risk`")
    else:
        need_choice(problems, f"{where}.severity", finding.get("severity"), SEVERITIES)
    need_text(problems, f"{where}.title", finding.get("title"))
    need_text(problems, f"{where}.problem", finding.get("problem"))
    need_text(problems, f"{where}.impact", finding.get("impact"), optional=True)
    need_text(problems, f"{where}.fix", finding.get("fix"), optional=True)
    if "rule" in finding and not (isinstance(finding["rule"], str) and finding["rule"].strip()):
        problems.append(f"{where}.rule: expected a non-empty string")

    places = as_list(problems, f"{where}.at", finding.get("at", []))
    for number, place in enumerate(places, 1):
        spot = f"{where}.at[{number}]"
        if not has_fields(problems, spot, place, ("file", "lines"), ("side", "note")):
            continue
        path = place.get("file")
        if not isinstance(path, str) or not path or path.startswith("/") or ".." in Path(path).parts:
            problems.append(f"{spot}.file: expected a path relative to the repository root")
        if line_span(place.get("lines")) is None:
            problems.append(f"{spot}.lines: expected a line number or [first, last]")
        need_choice(problems, f"{spot}.side", place.get("side", "new"), ("new", "old"))
        need_text(problems, f"{spot}.note", place.get("note"), optional=True)

    suggestion = finding.get("suggestion")
    if suggestion is not None and has_fields(problems, f"{where}.suggestion", suggestion, ("location", "lines")):
        number, lines = suggestion.get("location"), suggestion.get("lines")
        if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= len(places):
            problems.append(f"{where}.suggestion.location: expected the 1-based number of an `at` entry")
        elif isinstance(places[number - 1], dict) and places[number - 1].get("side") == "old":
            problems.append(f"{where}.suggestion.location: a suggestion replaces lines of the new side")
        if not isinstance(lines, list) or not lines or not all(isinstance(line, str) for line in lines):
            problems.append(f"{where}.suggestion.lines: expected a non-empty list of code lines")


class Git:
    def __init__(self, repository):
        self.repository = Path(repository)

    def run(self, *arguments):
        command = ["git", "-C", str(self.repository), "-c", "core.quotepath=off", *arguments]
        result = subprocess.run(command, capture_output=True, check=False)
        if result.returncode:
            reason = result.stderr.decode("utf-8", "replace").strip().split("\n")[0]
            raise ValueError(f"git {arguments[0]} failed: {reason}")
        return result.stdout.decode("utf-8", "replace")

    def diff(self, *arguments):
        return self.run("diff", "--no-ext-diff", "--no-color", "-M", *arguments)


def change_range(git, change):
    """Return the range facts shown in the report and the commit the change is compared with."""
    head = change.get("head")
    tip = head or "HEAD"
    start = git.run("merge-base", change["base"], tip).strip()
    facts = {
        "base": change["base"],
        "head": head or git.run("rev-parse", "--abbrev-ref", "HEAD").strip(),
        "baseSha": git.run("rev-parse", "--short", start).strip(),
        "headSha": git.run("rev-parse", "--short", tip).strip(),
        "commits": int(git.run("rev-list", "--count", f"{start}..{tip}")),
        "workingTree": head is None,
    }
    return facts, start


def changed_files(git, start, head, own_folder):
    """Return {path: file entry} for every file of the change, in Git's order, without the report's own folder."""
    target = [head] if head else []
    files = {}
    tokens = git.diff("--name-status", "-z", start, *target).split("\0")
    position = 0
    while position < len(tokens) and tokens[position]:
        code = tokens[position][0]
        if code in "RC":
            previous, path = tokens[position + 1], tokens[position + 2]
            files[path] = {"path": path, "status": "renamed", "previousPath": previous}
            position += 3
        else:
            path = tokens[position + 1]
            files[path] = {"path": path, "status": {"A": "added", "D": "deleted"}.get(code, "modified")}
            position += 2
    tokens = git.diff("--numstat", "-z", start, *target).split("\0")
    position = 0
    while position < len(tokens) and tokens[position]:
        added, removed, path = tokens[position].split("\t", 2)
        position += 1
        if not path:
            path = tokens[position + 1]
            position += 2
        files[path].update(added=0 if added == "-" else int(added), removed=0 if removed == "-" else int(removed))
        if added == "-":
            files[path]["binary"] = True
    if not head:
        for path in filter(None, git.run("ls-files", "--others", "--exclude-standard", "-z").split("\0")):
            data = (git.repository / path).read_bytes()
            binary = b"\0" in data
            files[path] = {"path": path, "status": "added", "added": 0 if binary else len(text_lines(data.decode("utf-8", "replace"))), "removed": 0}
            if binary:
                files[path]["binary"] = True
    return {path: entry for path, entry in files.items() if own_folder is None or not path.startswith(own_folder)}


def text_lines(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line.rstrip("\r") for line in lines]


def file_rows(git, path, entry, start, head):
    """Return every line of a file as (sign, text, old line number, new line number)."""
    def content(revision):
        if revision is None:
            target = git.repository / path
            if not target.is_file():
                raise ValueError(f"`{path}` is not a file of the working tree")
            return text_lines(target.read_text(encoding="utf-8", errors="replace"))
        return text_lines(git.run("show", f"{revision}:{path}"))

    if entry is None:
        try:
            return [(" ", text, number, number) for number, text in enumerate(content(head), 1)]
        except ValueError:
            raise ValueError(f"`{path}` is neither a file of the change nor a file at its head") from None
    if entry.get("binary"):
        raise ValueError(f"`{path}` is a binary file")
    if entry["status"] == "added":
        return [("+", text, None, number) for number, text in enumerate(content(head), 1)]
    if entry["status"] == "deleted":
        return [("-", text, number, None) for number, text in enumerate(content(start), 1)]

    paths = [entry["previousPath"], path] if "previousPath" in entry else [path]
    rows, old_number, new_number, inside = [], 1, 1, False
    for line in git.diff(WHOLE_FILE, start, *([head] if head else []), "--", *paths).removesuffix("\n").split("\n"):
        header = HUNK.match(line)
        if header:
            old_number, new_number, inside = int(header.group(1)), int(header.group(2)), True
        elif line.startswith("diff --git"):
            inside = False
        elif inside and not line.startswith("\\"):
            sign, text = (line[0], line[1:].rstrip("\r")) if line else (" ", "")
            rows.append((sign, text, None if sign == "+" else old_number, None if sign == "-" else new_number))
            old_number += sign != "+"
            new_number += sign != "-"
    return rows or [(" ", text, number, number) for number, text in enumerate(content(head), 1)]


def marked_rows(rows, place):
    """Return the first and the last row index the place covers."""
    side = place.get("side", "new")
    first, last = line_span(place["lines"])
    index_of = {row[2 if side == "old" else 3]: index for index, row in enumerate(rows)}
    missing = next((number for number in range(first, last + 1) if number not in index_of), None)
    if missing is not None:
        raise ValueError(f"line {missing} does not exist on the {side} side of `{place['file']}`")
    return index_of[first], index_of[last]


def indent_of(text):
    return len(text) - len(text.lstrip())


def enclosing_declaration(rows, start):
    """Return the nearest declaration above the excerpt that is indented less than its first code line."""
    limit = next((indent_of(row[1]) for row in rows[start:] if row[1].strip()), 0)
    for _, text, _, _ in reversed(rows[:start]):
        if text.strip() and indent_of(text) < limit and DECLARATION.search(text) and not CONTROL_FLOW.match(text):
            return text.strip()[:160]
    return ""


def excerpts(rows, spans):
    """Cut the marked rows with their surroundings out of a file; nearby cuts merge into one excerpt."""
    windows = []
    for first, last in sorted(spans):
        start, end = max(0, first - CONTEXT), min(len(rows) - 1, last + CONTEXT)
        if windows and start <= windows[-1][1] + GAP:
            windows[-1][1] = max(windows[-1][1], end)
        else:
            windows.append([start, end])
    return [
        {
            "oldStart": next((row[2] for row in rows[start:end + 1] if row[2] is not None), 0),
            "newStart": next((row[3] for row in rows[start:end + 1] if row[3] is not None), 0),
            "context": enclosing_declaration(rows, start),
            "lines": [row[0] + row[1] for row in rows[start:end + 1]],
        }
        for start, end in windows
    ]


def collect_code(git, review, own_folder=None):
    """Return the `review-code` value and, for every place of a finding, the first code line it marks.

    The value holds the change range, the files of the change, and the excerpts the findings point at.
    """
    facts, start = change_range(git, review["change"])
    head = review["change"].get("head")
    files = changed_files(git, start, head, own_folder)
    renamed = {entry["previousPath"]: path for path, entry in files.items() if "previousPath" in entry}
    rows_of, spans, marked, problems = {}, {}, [], []
    for finding in review["findings"]:
        for number, place in enumerate(finding.get("at", []), 1):
            path = place["file"]
            try:
                if path in renamed:
                    raise ValueError(f"`{path}` was renamed to `{renamed[path]}`; name the new path, with `side: old` for its previous lines")
                if path not in rows_of:
                    rows_of[path] = file_rows(git, path, files.get(path), start, head)
                span = marked_rows(rows_of[path], place)
                spans.setdefault(path, []).append(span)
                first_line = rows_of[path][span[0]][1].strip()
                marked.append(f"{finding['id']}  {Path(path).name}:{'-'.join(map(str, dict.fromkeys(line_span(place['lines']))))}  {first_line[:100]}")
            except ValueError as error:
                problems.append(f"{finding['id']}.at[{number}]: {error}")
    if problems:
        raise ReportError(problems)
    for path, file_spans in spans.items():
        entry = files.setdefault(path, {"path": path, "status": "unchanged", "added": 0, "removed": 0})
        entry["excerpts"] = excerpts(rows_of[path], file_spans)
    for entry in files.values():
        entry.pop("binary", None)
    return {"range": facts, "files": list(files.values())}, marked


def data_block(value):
    return "\n" + json.dumps(value, ensure_ascii=False, indent=1).replace("<", "\\u003c") + "\n  "


def build(source, repository=None, languages=None):
    """Write review.html beside the given review.json; return its path, both data values, and the marked lines."""
    global LANGUAGES
    try:
        settings = html_shell.settings_for(source.parent, languages)
    except ValueError as error:
        raise ReportError([str(error)]) from None
    LANGUAGES = settings.languages
    try:
        review = json.loads(source.read_text(encoding="utf-8-sig"), object_pairs_hook=html_shell.unique_object)
    except ValueError as error:
        raise ReportError([f"{source.name}: invalid JSON: {error}"]) from None
    problems = validate(review)
    if problems:
        raise ReportError(problems)
    try:
        root = Path(repository or subprocess.run(
            ["git", "-C", str(source.parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
        ).stdout.strip()).resolve()
        inside = source.parent.is_relative_to(root) and source.parent != root
        code, marked = collect_code(Git(root), review, f"{source.parent.relative_to(root).as_posix()}/" if inside else None)
    except subprocess.CalledProcessError:
        raise ReportError([f"{source.parent} is not inside a Git repository; pass --repo"]) from None
    except ValueError as error:
        raise ReportError([str(error)]) from None
    title = review["title"][LANGUAGES[0]] if isinstance(review["title"], dict) else review["title"]
    document = html_shell.render(
        "review", html.escape(f"{title} | Code review", quote=False),
        [("review", data_block(review)), ("review-code", data_block(code))], CONTENT, settings,
    )
    problems = html_shell.problems("review", document)
    if problems:
        raise ReportError(problems)
    target = source.with_suffix(".html")
    target.write_text(document, encoding="utf-8")
    return target, review, code, marked


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("review", type=Path, help="path to review.json; review.html is written beside it")
    parser.add_argument("--repo", type=Path, help="repository under review when review.json lies outside it")
    parser.add_argument("--languages", help="override the configured document languages, e.g. en,ru")
    args = parser.parse_args()
    try:
        target, review, code, marked = build(args.review.resolve(), args.repo, args.languages)
    except OSError as error:
        parser.exit(1, f"{args.review}: {error}\n")
    except ReportError as error:
        parser.exit(1, "".join(f"{args.review}: {problem}\n" for problem in error.problems))
    shown = [entry for entry in code["files"] if "excerpts" in entry]
    print(
        f"Built {target}: verdict {review['verdict']}, {len(review['findings'])} findings, "
        f"{sum(len(entry['excerpts']) for entry in shown)} code excerpts from {len(shown)} files."
    )
    if marked:
        print("Each finding marks the code starting at this line; confirm it is the line the finding is about:")
        print("\n".join(f"  {line}" for line in marked))


if __name__ == "__main__":
    main()
