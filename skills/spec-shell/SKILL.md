---
name: spec-shell
description: Shared HTML document shell, configuration and brand packs used by the spec, ticket-spec and code-review skills. Use when one of those skills tells you to stamp or check an HTML document, when setting up the document languages, brand pack (logo and colors) or design tool for these skills, or when changing the shell itself. Not a workflow of its own.
metadata:
  version: "2.1"
---

# Spec Shell

Support skill for `spec`, `ticket-spec` and `code-review`. Install it next to them: they link to files here as `../spec-shell/...` and run its script as `python3 <spec-shell>/scripts/html_shell.py`, where `<spec-shell>` is this directory. The design, Kotlin Multiplatform, and mobile review skills of this set read its [configuration](configuration.md) too.

| Need | Read |
| --- | --- |
| Languages, brand pack, design tool, per-project settings | [configuration.md](configuration.md) |
| Stamping, checking, and showing an HTML document | [html-review-shell.md](html-review-shell.md) |
| Components for a document's content script | [html-shell-components.md](html-shell-components.md) |
| Requirements and test-case interview, its ledger | [requirements-and-test-grill.md](requirements-and-test-grill.md), [requirements-grill-ledger.md](requirements-grill-ledger.md) |
| IDs, traceability, shared artifact rules | [artifacts-and-traceability.md](artifacts-and-traceability.md) |
| Gates and defaults shared by the workflows | [workflow-boundaries.md](workflow-boundaries.md) |
| Self-review before approval | [quality-gate.md](quality-gate.md) |
| What finished documents look like | [examples/](examples/) |

Commands:

```sh
python3 <spec-shell>/scripts/html_shell.py config [project-dir]          # merged configuration
python3 <spec-shell>/scripts/html_shell.py apply spec|ticket <document>  # stamp the shell
python3 <spec-shell>/scripts/html_shell.py check spec|ticket <document>  # verify shell and content
```

The scripts need only Python 3.9 or later; nothing is installed and no network is used.
