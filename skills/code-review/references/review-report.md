# Review Report

Use this reference for a review the user asked for. The deliverable is `review.html`: the verdict, the findings by section, and beside every finding the code lines it points at, shown as a diff with the comment under them. You write `review.json`; `scripts/review_report.py` validates it, takes every line of code from Git, and builds the page with the approved `review` shell.

## Workspace

Keep both files in the repository under review:

```text
spec/reviews/<review-slug>/
  review.json   the review you write
  review.html   the built report
```

Name the slug after the ticket or the branch, for example `bill-42-reminder-dispatch`. A repeated review of the same change updates the same folder.

## Steps

1. Finish the review under the skill's rules. Every finding has its section, severity, and exact places in the code.
2. Write `review.json` with the fields below.
3. Run `python3 <code-review>/scripts/review_report.py <path-to-review.json>`. Add `--repo <path>` when `review.json` lies outside the repository under review.
4. Correct every problem the script reports in `review.json` and run it again until it prints `Built`. Then read the list it prints: one line per place with the first code line that place marks. Each printed line must be the code its finding is about; correct `lines` where it is another line.
5. Answer in chat with the verdict, the number of findings by severity, and a link to `review.html`. The findings stay in the report.

The page is drawn entirely by the shell from the validated data, so a built report needs no browser check.

## Fields of review.json

```json
{
  "id": "BILL-42",
  "title": { "en": "Reminder dispatch" },
  "summary": { "en": "What exactly was reviewed." },
  "reviewed": "2026-11-27",
  "change": { "base": "master", "head": "BILL-42-reminder-dispatch" },
  "verdict": "changes",
  "conclusion": { "en": "The conclusion in two or three sentences." },
  "spec": "spec/bill-42-reminder-dispatch/spec.html",
  "checks": [
    { "name": { "en": "Compilation" }, "state": "passed", "note": "`./gradlew compileJava compileTestJava`" }
  ],
  "unchecked": [{ "en": "What could not be verified." }],
  "findings": [
    {
      "id": "F-01", "section": "transactions", "severity": "high",
      "title": { "en": "An HTTP call inside a transaction" },
      "problem": { "en": "`dispatchDue` is `@Transactional` and calls `notificationClient.send`." },
      "impact": { "en": "What it leads to." },
      "fix": { "en": "What to do." },
      "rule": "code-review · Transactions",
      "at": [
        { "file": "src/main/java/com/acme/billing/core/reminder/ReminderDispatchService.java", "lines": [47, 48],
          "note": { "en": "The transaction opens here." } },
        { "file": "src/main/java/com/acme/billing/output/http/notification/NotificationClient.java", "lines": 30 }
      ],
      "suggestion": { "location": 1, "lines": ["    public void dispatchDue(LocalDate businessDate) {"] }
    },
    { "id": "R-01", "section": "risks", "severity": "risk", "title": "…", "problem": "…" }
  ],
  "dod": [
    { "id": "AC-02", "state": "unmet", "text": "…", "evidence": "…", "findings": ["F-01"] }
  ]
}
```

- **Required fields** at the top level are `id` (the ticket or change the review is about, any string), `title` (one line), `summary`, `reviewed` (the date as `YYYY-MM-DD`), `change`, `verdict`, `conclusion`, and `findings` (an empty list when there are none); `spec`, `checks`, `unchecked`, `dod`, and `database` are optional. A finding needs `id`, `section`, `severity`, `title`, and `problem`; `impact`, `fix`, `rule`, `at`, and `suggestion` are optional. The id of a finding or a Definition of Done condition is one to four capital letters, a hyphen, and digits, and is unique within the review.
- **Text** is a string for a language-neutral value or an object with one entry per document language for prose, such as `{ "en": "…", "de": "…" }`. The document languages come from the [configuration](../../spec-shell/configuration.md) (`review_report.py --languages en,de` overrides them); the example shows an English-only setup. It is plain text: paragraphs separated by a blank line, flat `- ` lists, and `code` in backticks. The id of a finding or a Definition of Done condition, such as `F-03`, becomes a link.
- **`change`**: `base` is the branch or commit the change is compared with; the comparison starts at their merge base. `head` is the reviewed branch or commit. Leave `head` out to review the working tree, including uncommitted and untracked files.
- **`verdict`** follows from the content: `changes` with any `high` finding or `unmet` Definition of Done condition; `comments` with other findings or conditions that are `partial` or `unknown`; `clean` otherwise. Residual risks leave the verdict unchanged.
- **`findings`** hold everything from the `Review Output` sections of the skill except Definition of Done. `section` is `main`, `transactions`, `unused`, `tests`, `design`, `performance`, or `risks`, matching that order. `severity` is `high`, `medium`, or `low`; an entry of `risks` has `risk`. Ids are `F-01`, `F-02`, … for findings and `R-01`, … for risks.
- **`problem`, `impact`, `fix`** say what is wrong, what it leads to, and what to do. `rule` names the rule the finding rests on, as `<skill> · <section>` or the `AGENTS.md` section.
- **`at`** lists every place in the code the finding talks about; name at least one whenever the finding concerns existing code. `file` is the path from the repository root. `lines` is a line number or `[first, last]` in the reviewed version of the file; add `"side": "old"` with the previous version's numbers for removed lines. For a renamed file, `file` is the new path, also for places on the old side. A place may lie outside the diff: the script takes it from the head, or from the working tree when `head` is left out. `note` tells what this place shows; give it when a finding has several places.
- **`suggestion`** is an optional replacement for the lines of one `at` entry: `location` is that entry's number starting from 1 (an entry on the new side), and `lines` are the complete new lines with their indentation. Use it for a local fix of a few lines.
- **`checks`** are the validation actually run, each `passed`, `failed`, or `skipped`. **`unchecked`** lists what the review could not verify. **`spec`** is the path of the specification the change was checked against.
- **`database`** is optional. Add it when the change touches the schema or the review proposes a target schema: the report then gets a **Data** tab with the ERD and the SQL beneath it, drawn by the shell's `erdExplorer` and `copySql`. `erd` takes the `erdExplorer` shape from the shell components (`title`, `width`, `height`, `tables`, optional `id`, `caption`, `selected`, `relations`, `fieldRefs`); a table is `{ id, name, x, y, width, fields, status?, tone?, state?, about?, constraints?, refs? }` and a field `[column, type, keys, about, refs?, state?]`. Mark every added, changed or removed table, field and relation with `state` (`new`, `changed`, `removed`) and show only the change, as the database overview rules require. `flows` lists optional `flowGraph` models (`{ id, name, height, nodes, edges, caption? }`, nodes and edges as in the shell components) drawn between the ERD and the SQL to show how the stored data is written and read; `sql` lists `{ name, text, about? }` scripts in execution order; `title`, `lead` and `notes` are optional text. Refer from findings to the Data tab instead of a separate page.
- **`dod`** lists every Definition of Done condition of the specification with its `state`: `met`, `partial`, `unmet`, or `unknown` when the available changes cannot confirm it. `evidence` names the code, tests, or configuration behind the state, and `findings` links the findings that explain a condition that is not met. Keep the specification's ids, or number the conditions `DOD-1`, `DOD-2`, …. Leave `dod` out when there is no specification or it has no Definition of Done; the report then shows the section as not found.

The script accepts only these fields and reports each problem with the id of its entry.
