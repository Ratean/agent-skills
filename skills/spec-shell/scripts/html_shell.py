"""Stamp the approved HTML shell into a spec.html, ticket.html or review document, or verify that a document still carries it.

The shell is everything a document does not own: page markup, styles, and the shared runtime script.
A document owns only its title, its inline JSON data blocks, and its content script, which composes
pages from the runtime's `ui` components. Nothing is executed: the document is read as text.

`apply` takes the document languages and the brand pack from the configuration (see ../configuration.md);
`check` reads them back from the document itself, so it gives the same answer on every machine.
"""

import argparse
import base64
import fnmatch
import html
import json
import os
from pathlib import Path
import re
import struct


SHELL = Path(__file__).resolve().parents[1] / "shell"
ICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='6' fill='%23{color}'/%3E"
    "%3Cpath d='M10 8h12v16H10zM13 13h6m-6 4h6m-6 4h4' fill='none' stroke='white' stroke-width='1.6' "
    "stroke-linejoin='round'/%3E%3C/svg%3E"
)
DEFAULT_COLOR = "126655"
NOSCRIPT = "Enable JavaScript to view the {noun}."
VARIANTS = {
    "spec": {"kind": "spec", "noun": "specification"},
    "ticket": {"kind": "ticket", "noun": "ticket"},
    "review": {"kind": "review", "noun": "code review", "module": "review"},
}
# Names used by earlier versions of the shell.
ALIASES = {"backend": "spec", "unbranded": "ticket"}

DEFAULTS = {"languages": ["en"], "brand": None, "design": {"tool": "figma", "notes": ""}, "structure": {}}
LANGUAGE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*")
COLOR_TOKENS = (
    "paper", "page", "well", "ink", "muted", "line", "strong-line", "accent", "accent-soft", "on-accent", "focus",
    "amber", "amber-soft", "blue", "blue-soft", "red", "red-soft", "success", "success-soft", "graph-line",
    "code", "code-bg", "stripe-end", "shadow", "lift",
)
CSS_VALUE = re.compile(r"[^;{}<>]+")
IMAGE_TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


class Settings:
    """What a document is rendered with: its languages and, optionally, the brand style and identity."""

    def __init__(self, languages=("en",), brand=None):
        self.languages = tuple(languages)
        self.brand = brand  # None or {"name", "position", "caption", "css", "color"}

    def __eq__(self, other):
        return isinstance(other, Settings) and (self.languages, self.brand) == (other.languages, other.brand)


def canonical(variant):
    variant = ALIASES.get(variant, variant)
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant `{variant}`; use one of {', '.join(VARIANTS)}")
    return variant


# ---------------------------------------------------------------- configuration

def user_config_path():
    if os.environ.get("AGENT_SKILLS_CONFIG"):
        return Path(os.environ["AGENT_SKILLS_CONFIG"]).expanduser()
    base = Path(os.environ["XDG_CONFIG_HOME"]).expanduser() if os.environ.get("XDG_CONFIG_HOME") else Path.home() / ".config"
    return base / "agent-skills" / "config.json"


def project_config_path(directory):
    for folder in [directory, *directory.parents]:
        candidate = folder / ".agent-skills" / "config.json"
        if candidate.is_file():
            return candidate
    return None


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    except ValueError as error:
        raise ValueError(f"{path}: invalid JSON: {error}") from None
    if not isinstance(value, dict):
        raise ValueError(f"{path}: the configuration must be a JSON object")
    return value


def relative_path(value):
    return isinstance(value, str) and (value.startswith(".") or ("/" in value and not value.startswith(("/", "~"))))


def anchored(data, path):
    """Resolve a brand or structure file given as a relative path against the directory of the file that sets it."""
    brand = data.get("brand")
    if relative_path(brand):
        data = {**data, "brand": str((path.parent / brand).resolve())}
    structure = data.get("structure")
    if isinstance(structure, dict):
        data = {**data, "structure": {
            area: str((path.parent / value).resolve()) if relative_path(value) and value.endswith(".md") else value
            for area, value in structure.items()
        }}
    return data


def merge(base, override):
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def match_pattern(match):
    """Expand `~` and resolve the literal head of a `projects[].match` glob, so symlinked homes still match."""
    if not isinstance(match, str) or not match.strip():
        return None
    pattern = os.path.expanduser(match.strip())
    wildcard = min((pattern.find(char) for char in "*?[" if char in pattern), default=len(pattern))
    head = pattern[:wildcard]
    cut = head.rfind("/") + 1 if wildcard < len(pattern) else len(head)
    literal = head[:cut].rstrip("/") or "/"
    resolved = os.path.realpath(literal)
    return resolved + pattern[len(literal):] if literal != "/" else pattern


def load_config(directory):
    """Merge defaults, the user file, its matching `projects` entries and the nearest project file."""
    directory = Path(directory).expanduser().resolve()
    config, sources = dict(DEFAULTS), []
    user = user_config_path()
    if user.is_file():
        data = read_json(user)
        config = merge(config, anchored({key: value for key, value in data.items() if key != "projects"}, user))
        sources.append(str(user))
        for entry in data.get("projects") or []:
            pattern = match_pattern(entry.get("match"))
            if pattern and (fnmatch.fnmatch(str(directory), pattern) or fnmatch.fnmatch(str(directory) + "/", pattern)):
                config = merge(config, anchored({key: value for key, value in entry.items() if key != "match"}, user))
                sources.append(f"{user} projects[{entry.get('match')}]")
    project = project_config_path(directory)
    if project:
        config = merge(config, anchored({key: value for key, value in read_json(project).items() if key != "projects"}, project))
        sources.append(str(project))
    config.pop("projects", None)
    config["languages"] = validate_languages(config.get("languages"))
    return config, sources, (user if user.is_file() else None), project


def validate_languages(languages):
    if isinstance(languages, str):
        languages = [part for part in re.split(r"[\s,]+", languages) if part]
    if not isinstance(languages, list) or not languages:
        raise ValueError("`languages` must be a non-empty list of language codes such as [\"en\", \"ru\"]")
    for language in languages:
        if not isinstance(language, str) or not LANGUAGE.fullmatch(language):
            raise ValueError(f"`{language}` is not a language code such as en, ru or pt-BR")
    if len(set(languages)) != len(languages):
        raise ValueError("`languages` lists a language twice")
    return list(languages)


# ---------------------------------------------------------------- brand packs

def brand_directories(user_file, project_file):
    folders = [Path(part).expanduser() for part in os.environ.get("AGENT_SKILLS_BRANDS", "").split(os.pathsep) if part]
    if project_file:
        folders.append(project_file.parent / "brands")
    folders.append((user_file or user_config_path()).parent / "brands")
    return folders


def find_brand(reference, user_file=None, project_file=None):
    reference = str(reference)
    if "/" in reference or "\\" in reference or reference.startswith((".", "~")):
        candidate = Path(reference).expanduser()
        if (candidate / "brand.json").is_file():
            return candidate
    else:
        for folder in brand_directories(user_file, project_file):
            if (folder / str(reference) / "brand.json").is_file():
                return folder / str(reference)
    searched = ", ".join(str(folder) for folder in brand_directories(user_file, project_file))
    raise ValueError(f"brand pack `{reference}` not found (a directory path, or a name under: {searched})")


def image_size(data, suffix):
    """Return (width, height) of an svg, png, webp or jpeg image, or None when it cannot be read."""
    if suffix == ".svg":
        text = data.decode("utf-8", "replace")
        box = re.search(r"viewBox\s*=\s*[\"']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)", text)
        if box:
            return float(box.group(1)), float(box.group(2))
        width = re.search(r"<svg[^>]*\swidth\s*=\s*[\"']([\d.]+)", text)
        height = re.search(r"<svg[^>]*\sheight\s*=\s*[\"']([\d.]+)", text)
        return (float(width.group(1)), float(height.group(1))) if width and height else None
    if suffix == ".png" and data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if suffix == ".webp" and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if chunk == b"VP8 ":
            return struct.unpack("<HH", data[26:30])[0] & 0x3FFF, struct.unpack("<HH", data[26:30])[1] & 0x3FFF
        if chunk == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if suffix in (".jpg", ".jpeg"):
        position = 2
        while position + 9 < len(data):
            marker, length = data[position + 1], struct.unpack(">H", data[position + 2:position + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[position + 5:position + 9])
                return width, height
            position += 2 + length
    return None


def data_url(path):
    suffix = path.suffix.lower()
    if suffix not in IMAGE_TYPES:
        raise ValueError(f"{path}: use an svg, png, webp or jpeg logo")
    data = path.read_bytes()
    size = image_size(data, suffix)
    if not size or not size[0] or not size[1]:
        raise ValueError(f"{path}: cannot read the image size; give the svg a viewBox")
    return f"data:{IMAGE_TYPES[suffix]};base64,{base64.b64encode(data).decode('ascii')}", size


def load_brand(folder):
    """Turn a brand pack directory into the brand part of Settings."""
    folder = Path(folder)
    spec = read_json(folder / "brand.json")
    name = spec.get("name")
    if not isinstance(name, str) or not name.strip() or "\n" in name:
        raise ValueError(f"{folder / 'brand.json'}: `name` must be one line of text")
    rules = []
    colors = spec.get("colors") or {}
    for theme, selector in (("light", ":root[data-brand]"), ("dark", ':root[data-brand][data-theme="dark"]')):
        tokens = colors.get(theme) or {}
        unknown = sorted(set(tokens) - set(COLOR_TOKENS))
        if unknown:
            raise ValueError(f"{folder / 'brand.json'}: unknown color token(s) {', '.join(unknown)}; see configuration.md")
        bad = [key for key, value in tokens.items() if not isinstance(value, str) or not CSS_VALUE.fullmatch(value)]
        if bad:
            raise ValueError(f"{folder / 'brand.json'}: invalid value for {', '.join(bad)}")
        if tokens:
            rules.append(f"    {selector} {{ {' '.join(f'--{key}: {value};' for key, value in tokens.items())} }}")
    logo = spec.get("logo")
    position, caption = "start", True
    if logo:
        if not isinstance(logo, dict) or not logo.get("light"):
            raise ValueError(f"{folder / 'brand.json'}: `logo.light` names the logo file")
        position = logo.get("position", "start")
        if position not in ("start", "end"):
            raise ValueError(f"{folder / 'brand.json'}: `logo.position` is start or end")
        caption = logo.get("caption", True) is not False
        height = logo.get("height", 28)
        if not isinstance(height, (int, float)) or not 8 <= height <= 96:
            raise ValueError(f"{folder / 'brand.json'}: `logo.height` is a number of pixels between 8 and 96")
        light, (width, tall) = data_url(folder / logo["light"])
        rules.append(
            f"    :root[data-brand] .brand-logo {{ display: block; flex: none; height: {height}px; "
            f"aspect-ratio: {round(width, 3):g} / {round(tall, 3):g}; "
            f'background: url("{light}") no-repeat center / contain; }}'
        )
        if logo.get("dark"):
            dark, _ = data_url(folder / logo["dark"])
            rules.append(f'    :root[data-brand][data-theme="dark"] .brand-logo {{ background-image: url("{dark}"); }}')
    if spec.get("css"):
        extra = (folder / spec["css"]).read_text(encoding="utf-8").rstrip("\n")
        if re.search(r"</style", extra, re.I):
            raise ValueError(f"{folder / spec['css']}: the stylesheet must not contain </style")
        rules.append(extra)
    accent = ((colors.get("light") or {}).get("accent") or "").lstrip("#")
    color = accent if re.fullmatch(r"[0-9A-Fa-f]{6}", accent) else DEFAULT_COLOR
    return {"name": name.strip(), "position": position, "caption": caption, "css": "\n".join(rules), "color": color, "logo": bool(logo)}


def settings_for(directory, languages=None, brand=None):
    """Settings for a new or re-stamped document in `directory`; explicit arguments override the configuration."""
    config, _, user_file, project_file = load_config(directory)
    chosen = validate_languages(languages) if languages else config["languages"]
    reference = config.get("brand") if brand is None else (None if brand in ("", "none") else brand)
    pack = load_brand(find_brand(reference, user_file, project_file)) if reference else None
    return Settings(chosen, pack)


def settings_in(text):
    """Read the settings a stamped document was rendered with."""
    opening = re.search(r"<html\b([^>]*)>", text)
    attributes = dict(ATTRIBUTE.findall(opening.group(1))) if opening else {}
    languages = attributes.get("data-languages", "").split() or [attributes.get("lang", "en")]
    if "data-languages" not in attributes and attributes.get("lang") == "ru":
        languages = ["ru", "en"]  # documents stamped before languages were configurable
    brand = None
    if "data-brand" in attributes:
        style = re.search(r'  <style id="brand">\n(.*?)\n  </style>\n', text, re.S)
        icon = re.search(r"fill='%23([0-9A-Fa-f]{6})'", text)
        brand = {
            "name": html.unescape(attributes["data-brand"]),
            "position": attributes.get("data-brand-position", "start"),
            "caption": attributes.get("data-brand-caption") != "off",
            "css": style.group(1) if style else "",
            "color": icon.group(1) if icon else DEFAULT_COLOR,
            "logo": "data-brand-logo" in attributes,
        }
    return Settings(languages, brand)


def configuration_note(directory, settings):
    """Say when the configuration would stamp a re-stamped document differently, without changing it."""
    try:
        wanted = settings_for(directory)
    except ValueError:
        return ""
    differences = []
    if tuple(wanted.languages) != tuple(settings.languages):
        differences.append(f"languages {', '.join(wanted.languages)}")
    if (wanted.brand or {}).get("name") != (settings.brand or {}).get("name"):
        differences.append(f"brand {wanted.brand['name'] if wanted.brand else 'none'}")
    if not differences:
        return ""
    return (f" The configuration now says {' and '.join(differences)}; the document keeps its own."
            " Pass --languages or --brand to change it.")


def language_css(languages):
    rules = [f"    .lang-switch {{ --lang-count: {len(languages)}; }}"]
    for language in languages:
        rules.append(f'    html[lang="{language}"] [data-copy]:not([data-copy="{language}"]) {{ display: none !important; }}')
    return "\n".join(rules)


MODULE_SLOT = "      return Object.freeze(components);"
NEW_CONTENT = '\n    "use strict";\n\n  '

TITLE = re.compile(r"<title>(.*?)</title>", re.S)
SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S)
ATTRIBUTE = re.compile(r'([\w-]+)="([^"]*)"')
BLOCK_ID = re.compile(r"[A-Za-z][\w-]*")
MARKUP_IN_SCRIPT = re.compile(r"<!--|</?script", re.I)

# Names that reach the page, the network, or styling directly instead of through `ui`.
GLOBALS = (
    "document|window|globalThis|eval|Function|import|require|fetch|XMLHttpRequest|WebSocket|EventSource|Worker"
    "|importScripts|localStorage|sessionStorage|indexedDB|navigator|setTimeout|setInterval|requestAnimationFrame"
    "|MutationObserver|getComputedStyle|CSSStyleSheet|customElements|HTMLElement"
)
MEMBERS = (
    "innerHTML|outerHTML|insertAdjacentHTML|setAttribute|setAttributeNS|removeAttribute|toggleAttribute|className"
    "|classList|style|attributeStyleMap|cssText|attachShadow|shadowRoot|ownerDocument|parentNode|parentElement"
    "|getRootNode|querySelector|querySelectorAll|closest|addEventListener|constructor|prototype|__proto__"
)
FORBIDDEN = re.compile(rf"(?<![\w$.])(?:{GLOBALS})\b(?!\s*:)|(?<=\.)\s*(?:{MEMBERS})\b")
REGEX_AFTER = set("(,=:[!&|?{};+-*%<>~^")
CHANGE_STATES = ("new", "changed", "removed")
STATE_LITERAL = re.compile(r"""\s*(["'])(?:new|changed|removed)\1\s*""")
STRING_LITERAL = re.compile(r"""(["'])((?:\\.|(?!\1).)*)\1""")
VALUE_STRING = re.compile(r"""\s*(["'])((?:\\.|(?!\1).)*)\1""")
KEY = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*:")
REGEX_AFTER_WORD = re.compile(r"\b(?:return|typeof|case|in|of|delete|void|throw|new|else|do|yield|await)\s*$")


def render(variant, title, blocks, content, settings=None):
    variant = canonical(variant)
    settings = settings or Settings()
    spec, brand = VARIANTS[variant], settings.brand
    module = spec.get("module")
    runtime = read_part("shell.js")
    if module:
        if runtime.count(MODULE_SLOT) != 1:
            raise ValueError("shell.js has no single place for a kind module")
        runtime = runtime.replace(MODULE_SLOT, f"{read_part(module + '.js').lstrip(chr(10))}\n\n{MODULE_SLOT}")
    attributes = [
        f'lang="{settings.languages[0]}"', 'data-theme="light"', f'data-kind="{spec["kind"]}"',
        f'data-languages="{" ".join(settings.languages)}"',
    ]
    if brand:
        attributes.append(f'data-brand="{html.escape(brand["name"])}"')
        if brand["logo"]:
            attributes.append('data-brand-logo="true"')
        if brand["position"] != "start":
            attributes.append(f'data-brand-position="{brand["position"]}"')
        if not brand["caption"]:
            attributes.append('data-brand-caption="off"')
    return "".join([
        "<!doctype html>\n<html ", " ".join(attributes), ">\n<head>\n",
        '  <meta charset="utf-8">\n',
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n',
        '  <meta name="color-scheme" content="light dark">\n',
        "  <title>", title, "</title>\n",
        '  <link rel="icon" href="', ICON.format(color=brand["color"] if brand else DEFAULT_COLOR), '">\n',
        "  <style>\n", read_part("shell.css"), "\n", language_css(settings.languages), "\n  </style>\n",
        f'  <style id="kind-module">\n{read_part(module + ".css")}\n  </style>\n' if module else "",
        f'  <style id="brand">\n{brand["css"]}\n  </style>\n' if brand and brand["css"] else "",
        "</head>\n<body>\n",
        '  <noscript><p class="shell">', NOSCRIPT.format(noun=spec["noun"]), "</p></noscript>\n",
        *(f'  <script type="application/json" id="{block_id}">{body}</script>\n' for block_id, body in blocks),
        '  <script id="shell">\n', runtime, "\n  </script>\n",
        '  <script id="content">', content, "</script>\n",
        "</body>\n</html>\n",
    ])


def read_part(name):
    return (SHELL / name).read_text(encoding="utf-8").rstrip("\n")


def owned_parts(text):
    """Return the title, the (id, body) data blocks in order, and the content script body of a document."""
    title = TITLE.search(text)
    if title is None:
        raise ValueError("the document has no <title>")
    blocks, content = [], None
    for element in SCRIPT.finditer(text):
        attributes = dict(ATTRIBUTE.findall(element.group(1)))
        if attributes.get("type") == "application/json" and "id" in attributes and "src" not in attributes:
            blocks.append((attributes["id"], element.group(2)))
        elif attributes == {"id": "content"} and content is None:
            content = element.group(2)
        elif attributes != {"id": "shell"}:
            raise ValueError(
                "a script is neither a JSON data block, the shell, nor the one content script; "
                'keep document-specific code in <script id="content"> and data in application/json blocks'
            )
    if content is None:
        raise ValueError('the document has no <script id="content">')
    return title.group(1), blocks, content


def mask_literals(source):
    """Blank out comments, string, template and regex literal text so that only code remains, offsets preserved."""
    out = list(source)
    size = len(source)

    def blank(start, end):
        for position in range(start, min(end, size)):
            if out[position] != "\n":
                out[position] = " "

    def skip_quoted(start, quote):
        position = start + 1
        while position < size and source[position] != quote:
            position += 2 if source[position] == "\\" else 1
        blank(start + 1, position)
        return position + 1

    def skip_template_text(start):
        position = start
        while position < size:
            if source[position] == "\\":
                position += 2
            elif source[position] == "`":
                blank(start, position)
                return position + 1, True
            elif source.startswith("${", position):
                blank(start, position)
                return position + 2, False
            else:
                position += 1
        blank(start, size)
        return size, True

    def skip_regex(start):
        position, in_class = start + 1, False
        while position < size and source[position] != "\n":
            char = source[position]
            if char == "\\":
                position += 1
            elif char == "[":
                in_class = True
            elif char == "]":
                in_class = False
            elif char == "/" and not in_class:
                break
            position += 1
        blank(start + 1, position)
        return position + 1

    position, depth, expressions, last = 0, 0, [], ""
    while position < size:
        char = source[position]
        if source.startswith("//", position):
            end = source.find("\n", position)
            end = size if end < 0 else end
            blank(position, end)
            position = end
        elif source.startswith("/*", position):
            end = source.find("*/", position + 2)
            end = size if end < 0 else end + 2
            blank(position, end)
            position = end
        elif char in "'\"":
            position, last = skip_quoted(position, char), char
        elif char == "`" or (char == "}" and expressions and depth - 1 == expressions[-1]):
            if char == "}":
                depth -= 1
                expressions.pop()
            position, closed = skip_template_text(position + 1)
            if not closed:
                expressions.append(depth)
                depth += 1
            last = "`" if closed else "{"
        elif char == "/" and (not last or last in REGEX_AFTER or REGEX_AFTER_WORD.search("".join(out[max(0, position - 12):position]))):
            position, last = skip_regex(position), "/"
        else:
            depth += (char == "{") - (char == "}")
            if not char.isspace():
                last = char
            position += 1
    return "".join(out)


def matching(code, start):
    """Return the offset just past the bracket that closes the one at `start` in masked code."""
    depth = 0
    for position in range(start, len(code)):
        depth += (code[position] in "{[(") - (code[position] in "}])")
        if depth == 0:
            return position + 1
    return len(code)


def enclosing_object(code, position):
    """Return the (start, end) span of the innermost object literal around `position` in masked code."""
    depth = 0
    for start in range(position - 1, -1, -1):
        char = code[start]
        if char in "}])":
            depth += 1
        elif char in "{[(":
            if depth == 0:
                return (start, matching(code, start)) if char == "{" else None
            depth -= 1
    return None


def top_level_keys(code, start, end):
    """Map each key written directly in the object at code[start:end] to the offset of its value."""
    keys, depth, position = {}, 0, start
    while position < end:
        char = code[position]
        if char in "{[(":
            depth += 1
        elif char in "}])":
            depth -= 1
        elif depth == 1:
            key = KEY.match(code, position)
            if key and code[position - 1] in "{, \n\t":
                keys.setdefault(key.group(1), key.end())
                position = key.end()
                continue
        position += 1
    return keys


def items(code, start, end):
    """Yield the (start, end) spans of the comma-separated items directly inside code[start:end]."""
    depth, item = 0, start
    for position in range(start, end):
        char = code[position]
        if char in "{[(":
            depth += 1
        elif char in "}])":
            depth -= 1
        elif char == "," and depth == 0:
            yield item, position
            item = position + 1
    if code[item:end].strip():
        yield item, end


def has_field_state(content, code, start, end):
    """Tell whether a field written as an array or a helper call carries a state as one of its own items."""
    for field_start, field_end in items(code, start, end):
        opening = re.compile(r"\s*[\w$.]*\s*([\[(])").match(code, field_start)
        if opening is None:
            continue
        inner = opening.end()
        close = matching(code, opening.start(1)) - 1
        if any(STATE_LITERAL.fullmatch(content, part_start, part_end) for part_start, part_end in items(code, inner, min(close, field_end))):
            return True
    return False


def string_at(content, offset):
    """Return the string literal written at `offset`, or None when the value is computed."""
    literal = VALUE_STRING.match(content, offset)
    return literal.group(2) if literal else None


def schema_problems(content, code, first_line):
    """Every ERD table must show the change it makes; an unmarked table is allowed only as context of a change."""
    tables, relations, found = [], [], []
    seen = set()
    for match in re.finditer(r"(?<![\w$.])(fields|pairs)\s*:", code):
        span = enclosing_object(code, match.start())
        if span is None or span in seen:
            continue
        seen.add(span)
        start, end = span
        keys = top_level_keys(code, start, end)
        if "pairs" in keys:
            pairs_end = matching(code, code.index("[", keys["pairs"]))
            ends = {literal.group(2).split(".")[0] for literal in STRING_LITERAL.finditer(content, keys["pairs"], pairs_end)}
            relations.append((ends, "state" in keys))
        elif "fields" in keys and "name" in keys:
            bracket = code.find("[", keys["fields"])
            marked_fields = bracket >= 0 and has_field_state(content, code, bracket + 1, matching(code, bracket) - 1)
            state = (string_at(content, keys["state"]) or "computed") if "state" in keys else None
            tables.append((start, string_at(content, keys["id"]) if "id" in keys else None,
                           string_at(content, keys["name"]) or "?", state, marked_fields))
    marked = {table_id for _, table_id, _, state, _ in tables if state is not None}
    anchors = set().union(*(ends for ends, changed in relations if changed or ends & marked))
    for start, table_id, name, state, marked_fields in tables:
        line = first_line + code.count("\n", 0, start)
        if state is None and table_id not in anchors:
            found.append(
                f"line {line}: ERD table `{name}` has no state; mark it new, changed or removed, "
                "or show an unchanged table only as context linked to a changed one"
            )
        elif state is not None and state not in CHANGE_STATES + ("computed",):
            found.append(f"line {line}: ERD table `{name}` has state `{state}`; use new, changed or removed")
        elif state == "changed" and not marked_fields:
            found.append(f"line {line}: ERD table `{name}` is changed but none of its fields has a state; mark each changed field")
    return found


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


LEGACY_L = re.compile(r"(?<![\w$.])L\(\s*[\"'`]")
OBJECT_L = re.compile(r"(?<![\w$.])L\(\s*\{")
QUOTED_KEY = re.compile(r"""\s*(?:([A-Za-z_$][\w$-]*)|(["'])([^"']+)\2)\s*:""")


def language_problems(content, code, first_line, languages):
    """Report text values that miss a document language, and the two-argument form where it cannot apply."""
    found = []
    legacy_allowed = set(languages) == {"ru", "en"}
    for match in LEGACY_L.finditer(content):
        if code[match.start():match.start() + 2] != "L(":
            continue
        if not legacy_allowed:
            line = first_line + content.count("\n", 0, match.start())
            found.append(f"line {line}: `L(ru, en)` covers only Russian and English; write `L({{ {', '.join(f'{lang}: ...' for lang in languages)} }})`")
    for match in OBJECT_L.finditer(code):
        brace = match.end() - 1
        end = matching(code, brace)
        keys, depth, position = set(), 0, brace
        while position < end:
            char = code[position]
            if char in "{[(":
                depth += 1
            elif char in "}])":
                depth -= 1
            elif depth == 1 and code[position - 1] in "{,":
                key = QUOTED_KEY.match(content, position)
                if key:
                    keys.add(key.group(1) or key.group(3))
                    position = key.end()
                    continue
            position += 1
        missing = [language for language in languages if language not in keys]
        if missing:
            line = first_line + content.count("\n", 0, match.start())
            found.append(f"line {line}: text has no {', '.join(missing)}; write it in every document language")
    return found


def problems(variant, text):
    try:
        variant = canonical(variant)
        title, blocks, content = owned_parts(text)
        settings = settings_in(text)
    except ValueError as error:
        return [str(error)]
    found = []
    expected = render(variant, title, blocks, content, settings)
    if expected != text:
        actual_lines, expected_lines = text.split("\n"), expected.split("\n")
        line = next(
            (index for index, pair in enumerate(zip(actual_lines, expected_lines)) if pair[0] != pair[1]),
            min(len(actual_lines), len(expected_lines)),
        )
        wanted = expected_lines[line][:110] if line < len(expected_lines) else "end of document"
        found.append(f"line {line + 1}: the shell differs from the approved one; expected `{wanted.strip()}`; run apply")
    if not title.strip() or "<" in title or "\n" in title:
        found.append("the <title> must be one non-empty line of plain text")
    seen = set()
    for block_id, body in blocks:
        if not BLOCK_ID.fullmatch(block_id) or block_id in seen or block_id in ("shell", "content"):
            found.append(f"data block id `{block_id}` is invalid or repeated")
        seen.add(block_id)
        if "<" in body:
            found.append(f"data block `{block_id}`: write a literal < as \\u003c")
        try:
            json.loads(body, object_pairs_hook=unique_object)
        except ValueError as error:
            found.append(f"data block `{block_id}`: invalid JSON: {error}")
    first_line = text.count("\n", 0, text.index('<script id="content">')) + 1
    if MARKUP_IN_SCRIPT.search(content):
        found.append("content script: `<!--` and `<script` break the surrounding HTML; split such text")
    code = mask_literals(content)
    for match in FORBIDDEN.finditer(code):
        line = first_line + code.count("\n", 0, match.start())
        found.append(f"line {line}: content script uses `{match.group().strip()}`; compose pages only from ui components")
    found.extend(schema_problems(content, code, first_line))
    found.extend(language_problems(content, code, first_line, settings.languages))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    apply = commands.add_parser("apply", help="stamp the shell; keeps the title, data blocks and content script")
    check = commands.add_parser("check", help="verify the shell and the content script; changes nothing")
    for command in (apply, check):
        command.add_argument("variant", help=f"one of {', '.join(VARIANTS)}")
        command.add_argument("document", type=Path)
    apply.add_argument("--languages", help="override the configured languages, e.g. en,ru")
    apply.add_argument("--brand", help="override the configured brand: a brand pack name or path, or none")
    show = commands.add_parser("config", help="print the merged configuration for a directory")
    show.add_argument("directory", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    try:
        if args.command == "config":
            config, sources, _, _ = load_config(args.directory)
            print(json.dumps({**config, "sources": sources}, ensure_ascii=False, indent=2))
            return
        variant = canonical(args.variant)
        if args.command == "apply":
            exists = args.document.exists()
            text = args.document.read_text(encoding="utf-8-sig") if exists else None
            title, blocks, content = owned_parts(text) if exists else ("", [], NEW_CONTENT)
            directory = args.document.resolve().parent
            if exists and args.languages is None and args.brand is None:
                # Re-stamping keeps the document's own languages and brand; the configuration applies to new documents.
                settings = settings_in(text)
                note = configuration_note(directory, settings)
            else:
                current = settings_in(text) if exists else None
                settings = settings_for(directory, args.languages, args.brand)
                if current and args.brand is None and args.languages is not None:
                    settings = Settings(settings.languages, current.brand)
                if current and args.languages is None and args.brand is not None:
                    settings = Settings(current.languages, settings.brand)
                note = ""
            args.document.write_text(render(variant, title, blocks, content, settings), encoding="utf-8")
            brand = f", brand {settings.brand['name']}" if settings.brand else ""
            print(f"{'Updated' if exists else 'Created'} {args.document} with the {variant} shell "
                  f"(languages {', '.join(settings.languages)}{brand}).{note}")
            if not title.strip():
                print("Set the document's <title> before running check.")
            return
        found = problems(variant, args.document.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        where = getattr(args, "document", None) or getattr(args, "directory", None)
        parser.exit(1, f"{where}: {error}\n" if where else f"{error}\n")
    if found:
        parser.exit(1, "".join(f"{args.document}: {problem}\n" for problem in found))
    print(f"{args.document} carries the approved {variant} shell.")


if __name__ == "__main__":
    main()
