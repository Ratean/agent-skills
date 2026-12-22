# Agent Skills

Skills for specification-driven feature work with coding agents. They interview you about requirements and test cases, write one self-contained HTML specification per feature, plan the work in small approved steps, and then implement, test and review it, for Java/Kotlin backends, web applications and Kotlin Multiplatform mobile apps. Nothing is coded before you approve it. The skills use the open [Agent Skills](https://agentskills.io) format (a folder with a `SKILL.md`), so they are not tied to one agent.

| Skill | What it is for | Third-party skills it uses |
| --- | --- | --- |
| `spec` | Feature specifications as one HTML document per feature or change (backend, web and mobile profiles): requirements and test-case interview, implementation plan, step-by-step execution, sync with the code | `grilling` |
| `spec-shell` | Support skill, not used directly: the shared HTML document shell, configuration and brand packs | `grilling` |
| `ticket-spec` | Jira tasks and Trello cards drafted and reviewed as one HTML document per task or Epic | |
| `code-review` | Java and Kotlin code review with an HTML report | |
| `investigation` | How a running system behaves, from runtime and data evidence: incidents, callers, latency, metrics, SQL | |
| `java-kotlin-development` | Writing Java and Kotlin code to the project's rules | |
| `test` | Java and Kotlin tests | |
| `contract-and-schema-design` | APIs, events, database schemas, migrations and metrics | |
| `web-development` | Web application code: React, Next.js, Vite, Vue, Svelte | optional: `vercel-react-best-practices`, `vercel-composition-patterns`, `web-component-design`, `frontend-design`, `design-system-patterns`, `interaction-design`, `playwright` |
| `web-test` | Web tests: unit, component, integration, end-to-end | |
| `web-code-review` | Web code review against approved behavior and runtime evidence | |
| `product-design` | Interface design for web and Android/iOS: brief, references, several directions to choose from, states and worst-case data, critique, approval, visual acceptance, `DESIGN.md` | optional: `frontend-design`, `impeccable`, `ui-research`, `break-ui`, `emil-design-eng`, `web-design-guidelines`, `playwright`, `mobile-design-ios`, `mobile-design-android`, `ios-design-guidelines`, `android-design-guidelines` |
| `web-asset-generation` | Illustrations, icons and other image assets for web apps | |
| `kotlin-multiplatform-development` | Kotlin Multiplatform and Compose Multiplatform code for Android and iOS | |
| `kotlin-multiplatform-test` | Tests for Kotlin Multiplatform apps | |
| `mobile-code-review` | Kotlin Multiplatform code review | |
| `mobile-asset-generation` | Illustrations, icons and app icons for Android and iOS | |

Skills link to each other by relative path (`../spec-shell/...`), so installing one with the installers below also installs the skills it links to; many of them use `spec-shell`, and through it `grilling`. [dependencies.json](dependencies.json) records all of this. Third-party skills are never copied into this repository; the installers fetch them from their own sources:

| Third-party skill | Source |
| --- | --- |
| `grilling` | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `frontend-design` | [anthropics/skills](https://github.com/anthropics/skills) |
| `playwright` | [openai/skills](https://github.com/openai/skills) |
| `design-system-patterns`, `interaction-design`, `web-component-design` | [wshobson/agents](https://github.com/wshobson/agents) |
| `web-design-guidelines`, `vercel-react-best-practices`, `vercel-composition-patterns` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| `ui-research`, `break-ui`, `emil-design-eng` | [emilkowalski/skills](https://github.com/emilkowalski/skills) |
| `mobile-design-ios`, `mobile-design-android` | [ivan-magda/mobile-design-skills](https://github.com/ivan-magda/mobile-design-skills) |
| `ios-design-guidelines`, `android-design-guidelines` | [ehmo/platform-design-skills](https://github.com/ehmo/platform-design-skills) |

## Install

Everything, for your user, into the agents the [skills CLI](https://github.com/vercel-labs/skills) detects:

```sh
curl -fsSL https://raw.githubusercontent.com/Ratean/agent-skills/main/install.sh | sh
```

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/Ratean/agent-skills/main/install.ps1)))
```

The PowerShell script runs as a script block, so it takes options and leaves no variables or preferences behind in your session.

Or install our skills with the skills CLI and then only the third-party ones with the script:

```sh
npx skills add Ratean/agent-skills --global
curl -fsSL https://raw.githubusercontent.com/Ratean/agent-skills/main/install.sh | sh -s -- --deps-only
```

Selected skills for selected agents (dependencies follow automatically):

```sh
curl -fsSL https://raw.githubusercontent.com/Ratean/agent-skills/main/install.sh | sh -s -- --skill spec --skill code-review --agent claude-code
```

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/Ratean/agent-skills/main/install.ps1))) -Skill spec,code-review -Agent claude-code
```

| `install.sh` | `install.ps1` | Effect |
| --- | --- | --- |
| `--skill NAME` | `-Skill NAME,...` | Only these skills and what they need (repeatable) |
| `--agent NAME` | `-Agent NAME,...` | Passed to the skills CLI (`claude-code`, `codex`, `cursor`, `gemini-cli`, ...) |
| `--project` | `-Project` | Install into the current project instead of for your user |
| `--deps-only` / `--no-deps` | `-DepsOnly` / `-NoDeps` | Only / no third-party skills |
| `--required-only` | `-RequiredOnly` | Skip optional third-party skills |
| `--target DIR` | `-Target DIR` | Copy folders into `DIR` with git instead of using the skills CLI |
| `--dry-run` | `-DryRun` | Print what would run |

Without Node.js (no `npx`) the scripts fall back to git: they clone each source and copy the skill folders into `~/.agents/skills` (or `--target`). Codex, Cline, Warp, Zed and Pi read `~/.agents/skills`; Claude Code reads `~/.claude/skills`. To copy by hand, clone this repository and copy the folders under `skills/` into your agent's skills directory, keeping the folder names, then do the same for each third-party skill from its source.

## Works with any agent

The skills are plain Markdown plus a few Python 3.9+ scripts that use only the standard library and no network, so Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode and other agents that read Agent Skills can use them. Project rules come from the repository's `AGENTS.md`; for Claude Code, add `@AGENTS.md` to `CLAUDE.md`.

## Configuration

Optional. Without a configuration documents are English, unbranded and use Figma as the design tool. Settings live in `~/.config/agent-skills/config.json` (or `$AGENT_SKILLS_CONFIG`, or `$XDG_CONFIG_HOME/agent-skills/config.json` when `XDG_CONFIG_HOME` is set), with per-project overrides in its `projects` list or in a project's `.agent-skills/config.json`:

- `languages`: the languages every document is written in, for example `["en", "de"]`;
- `brand`: a brand pack with your logo and colors;
- `design.tool`: the tool you design in, by any name (default `figma`); `code` for a prototype in the repository, `none` for a written description;
- `structure`: your code layout per area (`backend`, `web`, `mobile`), as a Markdown file the development and review skills follow for new code; see [examples/structures/backend-layered.md](examples/structures/backend-layered.md).

See [examples/config.json](examples/config.json) and the full reference in [skills/spec-shell/configuration.md](skills/spec-shell/configuration.md). `python3 <skills directory>/spec-shell/scripts/html_shell.py config` (for example `~/.agents/skills` or `~/.claude/skills`) prints what applies to the current directory.

### Brand pack

A brand pack is a folder with a `brand.json`, a logo and optional CSS. Copy the sample and select it:

```sh
mkdir -p ~/.config/agent-skills/brands
cp -R examples/brands/acme ~/.config/agent-skills/brands/
```

```json
{
  "name": "Acme",
  "logo": { "light": "logo.svg", "dark": "logo-dark.svg", "height": 28 },
  "colors": {
    "light": { "accent": "#0047ab", "page": "#f4f6fb" },
    "dark": { "accent": "#93c1ff", "page": "#0f1622" }
  }
}
```

Set `"brand": "acme"` in your configuration. Keep private brand packs there, outside any repository.

## HTML documents

Specifications, tickets and review reports are single HTML files that work offline: tabs, a language switch, light and dark themes, contract cards, flow and database diagrams, and SQL blocks, with your brand when one is configured. Open the examples in [skills/spec-shell/examples/](skills/spec-shell/examples/) in a browser to see them.

## Versions

Each skill carries its own version in its `SKILL.md` frontmatter (`metadata.version`), as two numbers such as `1.0`. The second number grows when a skill gains or fixes something without breaking how you use it (`1.0` → `1.1`); the first grows when you need to change something on your side, such as your configuration or existing documents (`1.4` → `2.0`). Compare it with your installed copy to decide whether to update.

## Contributing

Issues and pull requests are welcome. Before you open one:

```sh
git config core.hooksPath .githooks         # privacy guard on every commit
sh scripts/check-private-terms.sh           # no private terms in shipped files
python3 scripts/check-skills.py             # SKILL.md frontmatter
python3 scripts/check-links.py              # relative links resolve
python3 scripts/check-dependencies.py       # dependencies.json matches the skills and installers
sh scripts/run-skill-tests.sh               # unit tests of the skill scripts
sh install.sh --dry-run
```

Maintainer note: when `~/.agents` is a checkout of this repository, its `skills/` folder is where the installers would write, so a real run refuses instead of overwriting the working tree with the published skills (dry runs say so). Use `--target DIR` (`-Target DIR`) to install elsewhere, or `--force-into-checkout` (`-ForceIntoCheckout`) to overwrite anyway.

After a skill gains or loses a link to another skill (a relative `../name/` path, or a script path such as `parents[2] / "name"`), run `python3 scripts/check-dependencies.py --fix`; it updates `requires` in dependencies.json and the copies embedded in both installers. A new third-party skill goes into dependencies.json by hand, never into `skills/`. CI runs the same checks.

## License

[MIT](LICENSE). Third-party skills keep their own licenses.
