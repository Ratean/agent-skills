      // Code review report. The `review` block holds the reviewer's verdict and findings; the `review-code` block
      // holds the change facts and the code excerpts taken from Git. A finding shows the lines it points at.
      Object.assign(icons, {
        review: ["M18 18m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0", "M6 6m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0", "M13 6h3a2 2 0 0 1 2 2v7M6 9v12"],
        comment: ["M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z"],
        check: ["m5 12.5 4.5 4.5L19 7.5"],
        alert: ["M12 3.5 21.5 20h-19Z", "M12 10v4.5m0 2.9v.1"],
        edit: ["M4 20h4L19.5 8.5l-4-4L4 16Z", "m13.5 6.5 4 4"]
      });
      kinds.review = {
        doc: L("Код-ревью", "Code review"),
        sections: L("Разделы ревью", "Review sections"),
        identity: () => [icon("review"), L("Код-ревью", "Code review")]
      };

      const severities = { high: L("Высокая", "High"), medium: L("Средняя", "Medium"), low: L("Низкая", "Low"), risk: L("Риск", "Risk") };
      const severityRank = Object.keys(severities);
      const tallyNames = {
        high: L("высокая важность", "high severity"), medium: L("средняя важность", "medium severity"),
        low: L("низкая важность", "low severity"), risk: L("остаточные риски", "residual risks")
      };
      const verdicts = {
        changes: { name: L("Нужны правки", "Changes required"), tone: "high", glyph: "alert" },
        comments: { name: L("Принято с замечаниями", "Approved with comments"), tone: "medium", glyph: "comment" },
        clean: { name: L("Замечаний нет", "No findings"), tone: "ok", glyph: "check" }
      };
      // The sections and their order repeat the review output of the code-review skill.
      const findingSections = [
        ["main", L("Основные замечания", "Main findings"), L("Ошибки логики, регрессии, нарушенные контракты, обработка ошибок, неоправданное дублирование.", "Logic errors, regressions, broken contracts, error handling, unjustified duplication.")],
        ["transactions", L("Транзакционность", "Transactionality"), L("Границы транзакций, внешние вызовы внутри них, риск частичной записи.", "Transaction boundaries, external calls inside them, partial-write risks.")],
        ["unused", L("Неиспользуемый код", "Unused code"), L("Классы, методы, поля и локальные переменные, которые никто не использует.", "Classes, methods, fields, and local variables that nothing uses.")],
        ["tests", L("Тесты", "Tests"), L("Пробелы покрытия, слабые проверки, тесты на детали реализации.", "Coverage gaps, weak assertions, tests bound to implementation details.")],
        ["dod", "Definition of Done", L("Условия готовности из спецификации и чем они подтверждены в коде и тестах.", "Completion conditions from the specification and their evidence in code and tests.")],
        ["design", L("Дизайн и читаемость", "Design and readability"), L("Размер и ответственность классов, SOLID, именование, плотность кода.", "Class size and responsibility, SOLID, naming, code density.")],
        ["performance", L("Производительность и БД", "Performance and database"), L("Запросы в цикле, лишние вызовы, пагинация, долгие транзакции.", "Queries in loops, redundant calls, paging, long transactions.")],
        ["risks", L("Остаточные риски", "Residual risks"), L("Не доказанные дефекты, которые стоит держать в поле зрения.", "Concerns that are not proven defects but deserve attention.")]
      ];
      const dodStates = {
        met: [L("Выполнено", "Met"), "teal"], partial: [L("Частично", "Partial"), "amber"],
        unmet: [L("Не выполнено", "Not met"), "red"], unknown: [L("Не подтверждено", "Not confirmed"), ""]
      };
      const checkStates = { passed: [L("пройдено", "passed"), "teal"], failed: [L("не пройдено", "failed"), "red"], skipped: [L("не запускалось", "not run"), ""] };
      const fileStates = {
        added: [L("новый", "new"), "teal"], modified: [L("изменён", "modified"), "blue"], deleted: [L("удалён", "deleted"), "red"],
        renamed: [L("переименован", "renamed"), "amber"], unchanged: [L("вне изменений", "outside the diff"), ""]
      };

      // Report text is plain: paragraphs, flat `- ` lists, `code` in backticks, and ids of findings as links.
      let linkable = new Set();
      const inlineText = text => text.split(/(`[^`]+`|\b[A-Z]{1,4}-\d+\b)/).map(part =>
        part[0] === "`" ? code(part.slice(1, -1)) : linkable.has(part) ? a(part) : part);
      const richText = text => text.split(/\n{2,}/).map(group => group.startsWith("- ")
        ? h("ul", null, group.split("\n").map(line => h("li", null, inlineText(line.replace(/^- /, "")))))
        : p(inlineText(group)));
      // A text value is a string or one string per document language; html_shell.py keeps the languages on <html>.
      const perLanguage = (tag, format, value) => languages.length === 1
        ? h(tag, { lang: languages[0] }, format(pick(value, languages[0])))
        : languages.map(lang => h(tag, { "data-copy": lang, lang }, format(pick(value, lang))));
      const prose = value => !value ? null : typeof value === "string" ? richText(value) : perLanguage("div", richText, value);
      const phrase = value => typeof value === "string" ? inlineText(value) : perLanguage("span", inlineText, value);

      const words = text => new Set(text.split(" "));
      const cStyle = /(\/\/.*|\/\*.*?(?:\*\/|$))|("""|"(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?)|(@[A-Za-z_]\w*)|(\b\d[\w.]*)|([A-Za-z_$][\w$]*)/g;
      const sqlStyle = /(--.*|\/\*.*?(?:\*\/|$))|('(?:''|[^'])*'?)|($^)|(\b\d[\d.]*)|([A-Za-z_][\w$]*)/g;
      const hashStyle = /((?:^|\s)#.*)|("(?:\\.|[^"\\])*"?|'[^']*'?)|($^)|(\b\d[\d.]*\b)|($^)/g;
      const java = { scan: cStyle, types: true, words: words("abstract assert boolean break byte case catch char class const continue default do double else enum extends final finally float for if implements import instanceof int interface long native new package permits private protected public record return sealed short static super switch synchronized this throw throws transient try var void volatile while yield true false null") };
      const kotlin = { scan: cStyle, types: true, words: words("abstract actual annotation as break by catch class companion const constructor continue data do else enum expect external false final finally for fun get if import in infix init inline inner interface internal is lateinit null object open operator out override package private protected public return sealed set super suspend this throw true try typealias val var vararg when where while") };
      const sql = { scan: sqlStyle, fold: true, words: words("add all alter and as asc begin between by cascade case check column commit constraint create default delete desc distinct drop else end exists foreign from group having if in index insert into is join key left limit not null offset on or order primary references returning right select set table then union unique update values when where with") };
      const hash = { scan: hashStyle, words: new Set() };
      const syntaxes = { java, kt: kotlin, kts: kotlin, gradle: kotlin, sql, yml: hash, yaml: hash, properties: hash };

      // Paints consecutive lines of one file as [tone, text] parts and remembers a comment or text block left open.
      function painter(path) {
        const syntax = syntaxes[path.slice(path.lastIndexOf(".") + 1).toLowerCase()];
        let open = null;
        return text => {
          if (!syntax) return [["", text]];
          const parts = [];
          let from = 0;
          if (open) {
            const end = text.indexOf(open.until);
            from = end < 0 ? text.length : end + open.until.length;
            parts.push([open.tone, text.slice(0, from)]);
            if (end >= 0) open = null;
          }
          syntax.scan.lastIndex = from;
          for (let match; from < text.length && (match = syntax.scan.exec(text));) {
            if (match.index > from) parts.push(["", text.slice(from, match.index)]);
            let [token, comment, string, annotation, number, word] = match;
            let tone = "";
            if (comment) {
              tone = "comment";
              if (token.startsWith("/*") && !token.endsWith("*/")) open = { until: "*/", tone };
            } else if (string) {
              tone = "string";
              if (token === '"""') {
                const end = text.indexOf(token, match.index + 3);
                token = text.slice(match.index, end < 0 ? text.length : end + 3);
                if (end < 0) open = { until: '"""', tone };
              }
            } else if (annotation) tone = "annotation";
            else if (number) tone = "number";
            else if (syntax.words.has(syntax.fold ? word.toLowerCase() : word)) tone = "keyword";
            else if (syntax.types && /^[A-Z]\w*[a-z]/.test(word)) tone = "type";
            parts.push([tone, token]);
            from = syntax.scan.lastIndex = match.index + token.length;
          }
          if (from < text.length) parts.push(["", text.slice(from)]);
          return parts;
        };
      }

      // An excerpt line is its diff sign followed by the text. Rows carry both line numbers, the indent width and
      // painted parts; the old and the new side of the file keep separate paint state.
      const indentOf = text => text.match(/^[ \t]*/)[0].replace(/\t/g, "    ").length;
      const excerptRows = file => (file.excerpts || []).map(excerpt => {
        const before = painter(file.path), after = painter(file.path);
        let oldLine = excerpt.oldStart ?? excerpt.newStart, newLine = excerpt.newStart;
        return excerpt.lines.map(line => {
          const sign = line[0] || " ", text = line.slice(1);
          const oldParts = sign === "+" ? null : before(text);
          const newParts = sign === "-" ? null : after(text);
          return { sign, parts: newParts || oldParts, indent: indentOf(text), old: oldParts && oldLine++, new: newParts && newLine++ };
        });
      });

      const baseName = path => path.slice(path.lastIndexOf("/") + 1);
      const locationLabel = loc => `${baseName(loc.file)}:${[].concat(loc.lines).join("–")}`;
      const markId = mark => `${mark.finding.id}.${mark.index + 1}`;
      const severityPill = level => h("span", { class: `sev sev-${level}` }, severities[level]);
      const diffStat = file => file.status !== "unchanged" && h("span", { class: "diffstat" },
        h("span", { class: "add" }, `+${file.added}`), h("span", { class: "del" }, `−${file.removed}`));

      function spotlight(el, glow = el) {
        glow.classList.remove("is-focus");
        void glow.offsetWidth;
        glow.classList.add("is-focus");
        return el;
      }

      // A mark is one location of a finding; it covers the rows whose line numbers fall into its range.
      function markedRows(rows, { loc }) {
        const side = loc.side === "old" ? "old" : "new";
        const [start, end = start] = [].concat(loc.lines);
        const hit = row => row[side] !== null && row[side] >= start && row[side] <= end;
        const first = rows.findIndex(hit);
        return first < 0 ? null : { first, last: rows.findLastIndex(hit) };
      }
      const resolves = (file, mark) => Boolean(file) && file.rows.some(rows => markedRows(rows, mark));

      function codeLine(row, twoSided, level) {
        const kind = row.sign === "+" ? " add" : row.sign === "-" ? " del" : "";
        return h("div", { class: `code-line${kind}${level ? ` is-target sev-${level}` : ""}` },
          twoSided && h("span", { class: "ln", "data-n": row.old ?? "" }),
          h("span", { class: "ln", "data-n": row.new ?? "" }),
          h("span", { class: "sign", "data-n": row.sign === "-" ? "−" : row.sign.trim() }),
          h("code", { class: "src", style: `--indent: ${row.indent}` }, row.parts.map(([tone, text]) => tone ? h("span", { class: `tok-${tone}` }, text) : text)));
      }

      function fileHead(file) {
        const cut = file.path.lastIndexOf("/") + 1;
        return h("figcaption", { class: "code-head" }, icon("file"),
          h("span", { class: "code-path" }, h("span", { class: "dir" }, file.path.slice(0, cut)), h("b", null, file.path.slice(cut)),
            file.previousPath && h("span", { class: "dir" }, ` ← ${file.previousPath}`)),
          pill(...fileStates[file.status]), diffStat(file));
      }

      // Shows the excerpts of a file that the marks point into. `context` trims an excerpt to the marked rows and
      // that many rows around them; `thread` builds the comment placed under the last row of a mark.
      function codeView(file, marks, { id, context, thread }) {
        const twoSided = file.status !== "unchanged";
        const lines = h("div", { class: "code-lines" });
        file.rows.forEach((rows, index) => {
          const spans = marks.map(mark => ({ mark, ...markedRows(rows, mark) })).filter(span => span.first !== undefined);
          if (!spans.length) return;
          const from = context === undefined ? 0 : Math.max(0, Math.min(...spans.map(span => span.first)) - context);
          const to = context === undefined ? rows.length - 1 : Math.min(rows.length - 1, Math.max(...spans.map(span => span.last)) + context);
          const shown = rows.slice(from, to + 1);
          const olds = shown.filter(row => row.old !== null), news = shown.filter(row => row.new !== null);
          const range = twoSided
            ? `@@ -${olds[0]?.old ?? 0},${olds.length} +${news[0]?.new ?? 0},${news.length} @@`
            : L(`Строки ${news[0].new}–${news.at(-1).new}`, `Lines ${news[0].new}–${news.at(-1).new}`);
          lines.append(h("div", { class: "code-hunk" }, range, h("span", null, file.excerpts[index].context)));
          for (let at = from; at <= to; at++) {
            const owner = spans.find(span => at >= span.first && at <= span.last);
            lines.append(codeLine(rows[at], twoSided, owner?.mark.finding.severity));
            for (const span of spans) if (span.last === at) lines.append(...[thread(span.mark)].filter(Boolean));
          }
        });
        return h("figure", { id, class: `code-file${twoSided ? "" : " single"}` }, fileHead(file), lines);
      }

      const bubble = (mark, ...content) => h("div", { class: `code-thread sev-${mark.finding.severity}` },
        h("div", { class: "bubble" }, icon("comment"), h("div", null, content)));
      const noteThread = mark => mark.loc.note && bubble(mark, prose(mark.loc.note));
      function fullThread(mark) {
        const thread = bubble(mark,
          h("div", { class: "bubble-head" }, a(mark.finding.id), severityPill(mark.finding.severity), h("b", null, phrase(mark.finding.title))),
          prose(mark.loc.note || mark.finding.problem));
        thread.id = markId(mark);
        diagramAnchors.set(thread.id, () => spotlight(thread, thread.firstElementChild));
        return thread;
      }

      // The proposed replacement of the marked lines, shown as the current lines against the new ones.
      function suggestionView(file, mark, replacement) {
        const rows = file.rows.find(candidate => markedRows(candidate, mark));
        const { first, last } = markedRows(rows, mark);
        const current = rows.slice(first, last + 1).filter(row => row.new !== null);
        const paint = painter(file.path);
        return h("figure", { class: "code-file suggestion" },
          h("figcaption", { class: "code-head" }, icon("edit"), h("b", null, L("Предлагаемая правка", "Suggested change")), mono(locationLabel(mark.loc))),
          h("div", { class: "code-lines" },
            current.map(row => codeLine({ ...row, sign: "-", old: row.new, new: null }, true)),
            replacement.map((text, index) => codeLine({ sign: "+", parts: paint(text), indent: indentOf(text), old: null, new: current[0].new + index }, true))));
      }

      function findingCard(finding, files) {
        const marks = (finding.at || []).map((loc, index) => ({ finding, loc, index }));
        const part = (title, text) => text && h("section", null, h("h5", null, title), prose(text));
        const views = [...new Set(marks.map(mark => mark.loc.file))].map(path => {
          const file = files.get(path);
          const own = marks.filter(mark => mark.loc.file === path);
          const found = own.filter(mark => resolves(file, mark));
          return [found.length > 0 && codeView(file, found, { context: 3, thread: noteThread }),
            own.filter(mark => !found.includes(mark)).map(mark =>
              note([L("Фрагмента нет в данных ревью: ", "The excerpt is missing from the review data: "), code(locationLabel(mark.loc))], "amber"))];
        });
        const proposed = finding.suggestion && marks[finding.suggestion.location - 1];
        const card = h("article", { id: finding.id, class: `finding sev-${finding.severity}` },
          h("header", { class: "finding-head" },
            h("span", { class: "finding-id" }, finding.id), severityPill(finding.severity), h("h4", null, phrase(finding.title)),
            marks.length > 0 && h("div", { class: "finding-where" }, marks.map(mark => a(markId(mark), [icon("file"), locationLabel(mark.loc)], "loc")))),
          h("div", { class: `finding-body${marks.length ? "" : " no-code"}` },
            h("div", { class: "finding-text" },
              part(L("Проблема", "Problem"), finding.problem), part(L("Влияние", "Impact"), finding.impact), part(L("Что сделать", "What to do"), finding.fix),
              finding.rule && h("p", { class: "finding-rule" }, L("Правило", "Rule"), ": ", finding.rule)),
            marks.length > 0 && h("div", { class: "finding-code" }, views,
              proposed && resolves(files.get(proposed.loc.file), proposed) && suggestionView(files.get(proposed.loc.file), proposed, finding.suggestion.lines))));
        diagramAnchors.set(finding.id, () => spotlight(card));
        return card;
      }

      // What a section holds: its findings, or for Definition of Done the conditions that are not met.
      function sectionState(report, key) {
        if (key === "dod") {
          const items = report.dod || [];
          const open = items.filter(item => item.state !== "met");
          const worst = ["unmet", "partial", "unknown"].find(state => open.some(item => item.state === state));
          return { total: items.length, count: open.length, tone: { unmet: "high", partial: "medium", unknown: "risk" }[worst] || "ok" };
        }
        const own = report.findings.filter(finding => finding.section === key);
        return { own, total: own.length, count: own.length, tone: severityRank.find(level => own.some(finding => finding.severity === level)) };
      }
      const countBadge = ({ count, tone }) => h("span", { class: `count sev-${tone}` }, String(count));
      const noneFound = () => h("p", { class: "none-found" }, icon("check"), L("Не найдено", "Not found"));

      function summaryPage(report, source) {
        const verdict = verdicts[report.verdict];
        const amount = level => report.findings.filter(finding => finding.severity === level).length;
        const ordered = [...report.findings].sort((left, right) => severityRank.indexOf(left.severity) - severityRank.indexOf(right.severity));
        const sectionName = key => findingSections.find(([id]) => id === key)[1];
        const changed = source.files.filter(file => file.status !== "unchanged");
        const sum = field => changed.reduce((total, file) => total + file[field], 0);
        return [
          block("verdict", L("Вердикт", "Verdict"), h("div", { class: "verdict" },
            h("div", { class: `sev-${verdict.tone}` }, h("div", { class: "verdict-call" }, icon(verdict.glyph), h("span", null, verdict.name)), prose(report.conclusion)),
            h("div", { class: "tally" }, severityRank.map(level => h("div", { class: amount(level) ? `sev-${level}` : "is-zero" },
              h("b", null, String(amount(level))), h("span", null, tallyNames[level])))))),
          block("sections", L("По разделам", "By section"), h("div", { class: "section-grid" }, findingSections.map(([key, title]) => {
            const state = sectionState(report, key);
            return a(`sec-${key}`, [h("span", null, title), state.count ? countBadge(state) : h("span", { class: "none" }, icon("check"),
              state.total ? L("выполнено", "met") : L("не найдено", "not found"))], `section-tile${state.count ? ` sev-${state.tone}` : " is-empty"}`);
          }))),
          block("all-findings", L("Все замечания", "All findings"), table(
            ["ID", L("Важность", "Severity"), L("Раздел", "Section"), L("Замечание", "Finding"), L("Где", "Where")],
            ordered.map(finding => [a(finding.id), severityPill(finding.severity), a(`sec-${finding.section}`, sectionName(finding.section), "nowrap"),
              phrase(finding.title), finding.at?.length ? h("div", { class: "finding-where" }, finding.at.map((loc, index) =>
                a(`${finding.id}.${index + 1}`, locationLabel(loc), "loc"))) : "—"]),
            L("Замечания по убыванию важности", "Findings by descending severity"))),
          block("scope", L("Что проверялось", "Review scope"), pairs([
            [L("Изменение", "Change"), [code(source.range.head), " → ", code(source.range.base)]],
            [L("Коммиты", "Commits"), [String(source.range.commits), " · ", code(`${source.range.baseSha}..${source.range.headSha}`),
              source.range.workingTree && [" + ", L("незакоммиченные изменения", "uncommitted changes")]]],
            [L("Файлы", "Files"), [String(changed.length), " · ", diffStat({ added: sum("added"), removed: sum("removed") })]],
            [L("Спецификация", "Specification"), report.spec ? code(report.spec) : L("не найдена", "not found")],
            [L("Проверки", "Checks"), h("ul", { class: "check-list" }, (report.checks || []).map(check =>
              h("li", null, h("span", null, check.name), pill(...checkStates[check.state]), prose(check.note))))],
            [L("Не проверялось", "Not checked"), report.unchecked?.length ? list(report.unchecked.map(prose)) : "—"]
          ]))
        ];
      }

      const findingsPage = (report, files) => findingSections.map(([key, title, lead]) => {
        const state = sectionState(report, key);
        return block(`sec-${key}`, [title, state.total > 0 && countBadge(state)], h("p", { class: "section-lead" }, lead),
          !state.total ? noneFound() : key === "dod" ? table(
            ["ID", L("Условие", "Condition"), L("Статус", "Status"), L("Чем подтверждено", "Evidence"), L("Замечания", "Findings")],
            report.dod.map(item => ({ id: item.id, cells: [mono(item.id), prose(item.text), pill(...dodStates[item.state]), prose(item.evidence), refs(item.findings || [])] })),
            L("Условия Definition of Done", "Definition of Done conditions")) : state.own.map(finding => findingCard(finding, files)));
      });

      function filesPage(report, source, files) {
        const marks = report.findings.flatMap(finding => (finding.at || []).map((loc, index) => ({ finding, loc, index })));
        const entries = source.files.map((file, index) => ({ file, id: `file-${index + 1}`, marks: marks.filter(mark => mark.loc.file === file.path && resolves(file, mark)) }));
        const commented = entries.filter(entry => entry.marks.length), clean = entries.filter(entry => !entry.marks.length);
        const railEntry = ({ file, id, marks: own }) => {
          const cut = file.path.lastIndexOf("/") + 1;
          const content = [h("span", { class: "name" }, file.path.slice(cut)), h("span", { class: "dir" }, h("bdi", null, file.path.slice(0, cut - 1))),
            h("span", { class: "facts" }, diffStat(file) || h("span", null, fileStates.unchanged[0]),
              [...new Set(own.map(mark => mark.finding))].map(finding => h("span", { class: `dot sev-${finding.severity}` })))];
          return own.length ? a(id, content, "") : h("div", null, content);
        };
        const rail = named(h("nav", { class: "file-rail" }, commented.map(railEntry),
          clean.length > 0 && h("details", null,
            h("summary", { class: "detail-title" }, L("Без замечаний", "No findings"), h("span", { class: "count" }, String(clean.length)), icon("chevron")),
            h("div", { class: "rail-rest" }, clean.map(railEntry)))), L("Файлы изменения", "Files of the change"));
        const stack = h("div", { class: "file-stack" }, commented.map(entry => codeView(entry.file, entry.marks, { id: entry.id, thread: fullThread })));
        return [block("code", L("Код с замечаниями", "Code with findings"), h("div", { class: "review-files" }, rail, stack))];
      }

      // The optional schema view: the ERD of the reviewed or proposed change and the SQL beneath it.
      // Review data is plain text with `code` spans, so the schema texts go through the same inline formatting.
      const schemaText = value => value && (typeof value === "string" || isText(value)) ? phrase(value) : value;
      const schema = erd => ({ ...erd, caption: schemaText(erd.caption),
        tables: erd.tables.map(table => ({ ...table, about: schemaText(table.about),
          fields: table.fields.map(field => field.map((part, index) => index === 3 ? schemaText(part) : part)) })),
        relations: (erd.relations || []).map(relation => ({ ...relation, about: schemaText(relation.about), summary: schemaText(relation.summary) })) });
      const dataPage = database => [
        block("db-schema", L("Схема и связи", "Schema and relationships"), erdExplorer(schema(database.erd))),
        ...(database.flows || []).map(flow => block(`db-flow-${flow.id}`, flow.name, flowGraph({ ...flow,
          nodes: flow.nodes.map(node => ({ ...node, body: schemaText(node.body), refs: node.refs || [] })) }, flow.caption && phrase(flow.caption)))),
        ...(database.sql || []).map((script, index) => block(`db-sql-${index + 1}`, script.name,
          script.about && prose(script.about), copySql(script.text))),
        database.notes && block("db-notes", L("Пояснения", "Notes"), prose(database.notes))
      ].filter(Boolean);

      // Builds the whole report from the `review` and `review-code` blocks.
      function review() {
        const report = data("review"), source = data("review-code");
        const files = new Map(source.files.map(file => [file.path, Object.assign(file, { rows: excerptRows(file) })]));
        const changed = source.files.filter(file => file.status !== "unchanged");
        const verdict = verdicts[report.verdict];
        linkable = new Set([...report.findings, ...(report.dod || [])].map(entry => entry.id));
        mount({
          id: report.id,
          status: h("span", { class: `sev sev-${verdict.tone}` }, verdict.name),
          title: report.title,
          summary: report.summary,
          meta: [
            [L("Ветка", "Branch"), [code(source.range.head), source.range.workingTree && [" + ", L("рабочая копия", "working tree")]]],
            [L("База", "Base"), code(source.range.base)],
            [L("Коммиты", "Commits"), String(source.range.commits)],
            [L("Файлы", "Files"), String(changed.length)],
            [L("Строки", "Lines"), diffStat({ added: changed.reduce((total, file) => total + file.added, 0), removed: changed.reduce((total, file) => total + file.removed, 0) })],
            [L("Дата ревью", "Reviewed"), report.reviewed]
          ],
          pages: [
            { id: "summary", tab: L("Итог", "Summary"), title: L("Итог ревью", "Review summary"), render: () => summaryPage(report, source) },
            { id: "findings", tab: [L("Замечания", "Findings"), h("span", { class: "count" }, String(report.findings.length))],
              title: L("Замечания по разделам", "Findings by section"),
              lead: L("Каждое замечание показано вместе со строками кода, к которым оно относится.", "Every finding is shown with the code lines it refers to."),
              render: () => findingsPage(report, files) },
            { id: "files", tab: L("По файлам", "By file"), title: L("Замечания в коде", "Findings in code"),
              lead: L("Те же замечания в порядке кода: комментарий стоит под строками, к которым относится.", "The same findings in code order: each comment sits under the lines it refers to."),
              render: () => filesPage(report, source, files) },
            report.database && { id: "data", tab: L("Данные", "Data"), title: report.database.title || L("Схема БД", "Database schema"),
              lead: report.database.lead && phrase(report.database.lead), render: () => dataPage(report.database) }
          ].filter(Boolean),
          footer: [mono(`${report.id} / ${source.range.headSha}`), L("Отчёт код-ревью", "Code review report")]
        });
      }
      components.review = review;
