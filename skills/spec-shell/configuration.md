# Configuration

The skills in this set read one optional JSON configuration. Without it they use the defaults below, so a fresh install works with no setup.

## Where the configuration is found

Settings are merged in this order; a later source overrides an earlier one, key by key:

1. Built-in defaults.
2. The user file: `$AGENT_SKILLS_CONFIG` when set, otherwise `$XDG_CONFIG_HOME/agent-skills/config.json`, otherwise `~/.config/agent-skills/config.json`.
3. Each entry of the user file's `projects` list whose `match` glob matches the project directory, in list order.
4. The project file: the nearest `.agent-skills/config.json` found walking up from the project directory (the directory of the document being written, or the working directory).

`html_shell.py config [<path>]` prints the merged result for a directory, so an agent never has to merge files by hand.

## Keys

```json
{
  "languages": ["en"],
  "brand": null,
  "design": { "tool": "none", "notes": "" },
  "structure": { "backend": "structures/backend.md" },
  "projects": [
    { "match": "~/work/acme/**", "brand": "acme", "languages": ["en", "de"] }
  ]
}
```

| Key | Default | Meaning |
| --- | --- | --- |
| `languages` | `["en"]` | Languages every HTML document is written in, as BCP 47 codes (`en`, `ru`, `de`, `pt-BR`). The first one is shown when a reader opens the document. One language hides the language switch. Write every prose text in every listed language. |
| `brand` | `null` | A brand pack for HTML documents: a name looked up in the brand directories, or a path to a brand pack directory; a relative path is resolved against the directory of the file that sets it. `null` uses the neutral built-in look. |
| `design.tool` | `"none"` | Where UI design for a feature lives: `figma`, `penpot`, `sketch`, `code` (a runnable prototype in the repository), `other` (described in `design.notes`), or `none` (no visual design step; describe the UI in the specification). |
| `design.notes` | `""` | Free text for the design step: file links, team conventions, the tool's name when `tool` is `other`. |
| `structure` | `{}` | The code layout for new code, per area: `backend`, `web`, `mobile`. A value is a path to a Markdown file that describes the layout (relative paths are read from the folder of the file that sets them), or the description itself as a string. The development and review skills follow it after the existing project's own structure; without it they apply only their general principles. A layout file names the folders or packages, what belongs in each, how a feature is sliced, and any limits such as classes per package. |
| `projects` | `[]` | Per-project overrides kept in the user file, so a team's settings need no file in the team's repository. `match` is a glob against the absolute project directory; `~` expands to the home directory. Every other key in an entry overrides the same key above. |

Unknown keys are ignored, so a newer configuration still works with an older skill.

## Brand packs

A brand pack is a directory:

```
acme/
├── brand.json
├── logo.svg          # any web image: svg, png, webp
├── logo-dark.svg     # optional, for the dark theme
└── extra.css         # optional
```

```json
{
  "name": "Acme",
  "logo": { "light": "logo.svg", "dark": "logo-dark.svg", "height": 28, "position": "start", "caption": true },
  "colors": {
    "light": { "accent": "#0047ab", "page": "#f4f6fb" },
    "dark": { "accent": "#93c1ff", "page": "#0f1622" }
  },
  "css": "extra.css"
}
```

- `name` is required. It becomes the logo's accessible name.
- `logo` is optional. `light` is required inside it; `dark` falls back to `light`. `height` is in CSS pixels (default 28). `position` is `start` (before the document title, default) or `end` (after the switches). `caption: false` hides the document-kind caption next to the logo.
- `colors` overrides any of the shell's color tokens for each theme; a token left out keeps the built-in value. Tokens: `paper`, `page`, `well`, `ink`, `muted`, `line`, `strong-line`, `accent`, `accent-soft`, `on-accent`, `focus`, `amber`, `amber-soft`, `blue`, `blue-soft`, `red`, `red-soft`, `success`, `success-soft`, `graph-line`, `code`, `code-bg`, `stripe-end`, `shadow`, `lift`. `html_shell.py` rejects an unknown token so a typo does not pass silently.
- `css` is an optional stylesheet for anything the tokens do not cover. It is scoped by the author; keep selectors under `:root[data-brand]`.

`html_shell.py` embeds the logo and styles into the document, so a branded document stays one self-contained file.

Brand names are looked up in, in order: the directories in `$AGENT_SKILLS_BRANDS` (separated by `:`, or `;` on Windows), `brands/` next to the project file, and `brands/` next to the user file (by default `~/.config/agent-skills/brands/`). Keep private brand packs there, outside any public repository.

## Languages in documents

The shell's own labels (buttons, legends, the language switch) exist in English and Russian and fall back to English for other languages; adding a language to them is a small change to `shell/shell.js`. The language switch names each language in the reader's current language through the browser. Document text is the author's: every prose value is an object keyed by language code, `L({ en: "Added", de: "Hinzugefügt" })`. A value missing for a listed language is shown in English or the first listed language, and `html_shell.py check` reports it.
