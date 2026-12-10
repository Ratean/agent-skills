"""Read canonical tracker fields from ticket.html without executing its scripts."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re


CONTENT_ID = "ticket-content"
LANGUAGE_CODE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*")


class TicketContentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = None
        self.collecting = False

    def handle_starttag(self, tag, attrs):
        if ("id", CONTENT_ID) not in attrs:
            return
        attributes = dict(attrs)
        if (
            tag != "script"
            or attributes.get("type") != "application/json"
            or "src" in attributes
            or len(attributes) != len(attrs)
            or self.parts is not None
        ):
            raise ValueError("expected one inline application/json ticket-content block")
        self.parts = []
        self.collecting = True

    def handle_data(self, data):
        if self.collecting:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.collecting = False


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_languages(value):
    """Split a comma-separated list of language codes, as configured for the documents."""
    languages = [code.strip() for code in value.split(",") if code.strip()]
    if not languages or len(set(languages)) != len(languages):
        raise ValueError(f"expected distinct comma-separated language codes, got: {value!r}")
    for code in languages:
        if not LANGUAGE_CODE.fullmatch(code):
            raise ValueError(f"not a BCP 47 language code: {code!r}")
    return languages


def read_payloads(source, languages=None):
    """Return the payload per language code; with `languages`, require exactly those codes."""
    parser = TicketContentParser()
    parser.feed(source.decode("utf-8-sig"))
    parser.close()
    if parser.parts is None or parser.collecting:
        raise ValueError("missing or unclosed ticket-content block")

    payloads = json.loads("".join(parser.parts), object_pairs_hook=unique_object)
    if not isinstance(payloads, dict) or not payloads:
        raise ValueError("ticket-content must be an object keyed by language code")
    for language in payloads:
        if not LANGUAGE_CODE.fullmatch(language):
            raise ValueError(f"ticket-content key is not a BCP 47 language code: {language!r}")
    if languages is not None and set(payloads) != set(languages):
        raise ValueError(f"ticket-content must contain exactly: {', '.join(languages)}; found: {', '.join(payloads)}")
    for language, payload in payloads.items():
        if not isinstance(payload, dict) or set(payload) != {"title", "description"}:
            raise ValueError(f"{language} must contain only title and description")
        for key, value in payload.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{language}.{key} must be a non-empty string")
        title = payload["title"]
        if title.strip() != title or title.splitlines() != [title]:
            raise ValueError(f"{language}.title must be a single line without outer whitespace")
    return payloads


def payload_hash(language, payload):
    fields = [language, payload["title"], payload["description"]]
    return sha256(json.dumps(fields, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticket", type=Path)
    parser.add_argument("--languages", help="comma-separated configured language codes the block must contain exactly, e.g. en,de")
    parser.add_argument("--language", help="also include this language's exact title and description")
    args = parser.parse_args()
    try:
        languages = parse_languages(args.languages) if args.languages else None
        source = args.ticket.read_bytes()
        payloads = read_payloads(source, languages)
        if args.language and args.language not in payloads:
            raise ValueError(f"no {args.language} variant; available: {', '.join(payloads)}")
        result = {
            "html_sha256": sha256(source).hexdigest(),
            "payload_sha256": {language: payload_hash(language, payload) for language, payload in payloads.items()},
        }
        if args.language:
            result["payload"] = payloads[args.language]
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{args.ticket}: {error}\n")


if __name__ == "__main__":
    main()
