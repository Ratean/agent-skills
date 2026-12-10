"""Read selected records from a spec.html without loading or executing the document.

The reader extracts the inline application/json data blocks and prints only the requested part.
Field names inside a block belong to each specification, so every command tolerates their absence.
"""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re


LEDGER_ID = "requirements-grill-record"
PENDING_STATUSES = {"AWAITING_ANSWER", "OPEN", "CONFLICT"}
PATH_TOKEN = re.compile(r"\.?([^.\[\]]+)|\[(\d+)\]")


class DataBlockParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.blocks = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag != "script" or attributes.get("type") != "application/json":
            return
        block_id = attributes.get("id")
        if not block_id or "src" in attributes or len(attributes) != len(attrs):
            raise ValueError("an application/json block needs one id and inline content")
        if block_id in self.blocks:
            raise ValueError(f"duplicate data block: {block_id}")
        self.blocks[block_id] = []
        self.current = block_id

    def handle_data(self, data):
        if self.current is not None:
            self.blocks[self.current].append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_blocks(source):
    parser = DataBlockParser()
    parser.feed(source.decode("utf-8-sig"))
    parser.close()
    if parser.current is not None:
        raise ValueError(f"unclosed data block: {parser.current}")
    blocks = {}
    for block_id, parts in parser.blocks.items():
        try:
            blocks[block_id] = json.loads("".join(parts), object_pairs_hook=unique_object)
        except json.JSONDecodeError as error:
            raise ValueError(f"{block_id}: invalid JSON: {error}") from error
    return blocks


def size(value):
    return len(json.dumps(value, ensure_ascii=False))


def outline(value, depth):
    if isinstance(value, dict):
        if depth == 0:
            return f"object[{len(value)}]"
        return {key: outline(item, depth - 1) for key, item in value.items()}
    if isinstance(value, list):
        if depth == 0 or not value:
            return f"array[{len(value)}]"
        return {"length": len(value), "first": outline(value[0], depth - 1)}
    if isinstance(value, str):
        return f"string[{len(value)}]"
    return value


def select(value, path):
    position = 0
    while position < len(path):
        token = PATH_TOKEN.match(path, position)
        if token is None:
            raise ValueError(f"invalid path near: {path[position:]}")
        key, index = token.groups()
        try:
            value = value[key] if key is not None else value[int(index)]
        except (KeyError, IndexError, TypeError):
            raise ValueError(f"path does not exist: {path[:token.end()]}") from None
        position = token.end()
    return value


def find_by_id(value, wanted, path=""):
    if isinstance(value, dict):
        if value.get("id") in wanted:
            yield path, value
        for key, item in value.items():
            yield from find_by_id(item, wanted, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from find_by_id(item, wanted, f"{path}[{index}]")


def progress(record):
    result = {"id": record.get("id")}
    for key in ("state", "status"):
        if key in record:
            result[key] = record[key]
    return result


def step_progress(blocks):
    summary = []
    for block_id, block in blocks.items():
        steps = block.get("steps") if isinstance(block, dict) and block_id != LEDGER_ID else None
        for step in steps if isinstance(steps, list) else []:
            if not isinstance(step, dict):
                continue
            entry = progress(step)
            substeps = step.get("substeps")
            if isinstance(substeps, list):
                entry["substeps"] = [progress(item) for item in substeps if isinstance(item, dict)]
            summary.append(entry)
    return summary


def current_state(blocks):
    ledger = blocks.get(LEDGER_ID)
    if not isinstance(ledger, dict):
        raise ValueError(f"missing {LEDGER_ID} block")
    state = ledger.get("state")
    questions = ledger.get("questions")
    questions = [item for item in questions if isinstance(item, dict)] if isinstance(questions, list) else []
    next_question = state.get("nextQuestion") if isinstance(state, dict) else None
    pending = [
        item for item in questions if item.get("id") == next_question or item.get("status") in PENDING_STATUSES
    ]
    approvals = {
        block_id: block["approval"]
        for block_id, block in blocks.items()
        if block_id != LEDGER_ID and isinstance(block, dict) and "approval" in block
    }
    return {"ledger_state": state, "pending_questions": pending, "approval": approvals, "steps": step_progress(blocks)}


def block_by_id(blocks, block_id):
    if block_id not in blocks:
        raise ValueError(f"unknown block {block_id}; available: {', '.join(blocks) or 'none'}")
    return blocks[block_id]


def run(args, source):
    blocks = read_blocks(source)
    if args.command == "state":
        return current_state(blocks)
    if args.command == "find":
        wanted = set(args.ids)
        matches = [
            {"block": block_id, "path": path, "value": value}
            for block_id, block in blocks.items()
            for path, value in find_by_id(block, wanted)
        ]
        missing = sorted(wanted - {match["value"]["id"] for match in matches})
        if missing:
            raise ValueError(f"id not found: {', '.join(missing)}")
        return matches
    if args.command == "get":
        return select(block_by_id(blocks, args.block), args.path)
    if args.command == "outline":
        return outline(select(block_by_id(blocks, args.block), args.path), args.depth)
    return {
        "html_sha256": sha256(source).hexdigest(),
        "blocks": {block_id: {"chars": size(block), "outline": outline(block, 1)} for block_id, block in blocks.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("state", help="ledger state, pending questions, approval record, and step progress")
    find = commands.add_parser("find", help="every record whose id equals one of the given IDs")
    find.add_argument("ids", nargs="+", metavar="ID", help="for example STEP-03, Q-12, TC-05, API-02")
    get = commands.add_parser("get", help="the value at a path inside one block")
    get.add_argument("block")
    get.add_argument("path", nargs="?", default="", help="for example steps[2].substeps[0]")
    shape = commands.add_parser("outline", help="keys, types, and sizes at a path, without the values")
    shape.add_argument("block")
    shape.add_argument("path", nargs="?", default="")
    shape.add_argument("--depth", type=int, default=2)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args, args.spec.read_bytes()), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{args.spec}: {error}\n")


if __name__ == "__main__":
    main()
