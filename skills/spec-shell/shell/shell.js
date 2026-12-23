    "use strict";

    // Shared runtime of spec.html and ticket.html. html_shell.py stamps this script into every document and
    // verifies it byte for byte, so a document composes its pages only from the components exported as `ui`.
    const ui = (() => {
      // Document languages come from the <html data-languages> attribute that html_shell.py stamps from the configuration.
      const languages = (document.documentElement.dataset.languages || "en").split(" ");
      // Text is `L({ en, ru, ... })`; the two-argument `L(ru, en)` is the older Russian and English form.
      const L = (...values) => values.length === 1 && values[0] && typeof values[0] === "object" && !(values[0] instanceof Node)
        ? values[0] : { ru: values[0], en: values[1] };
      // Controls (zoom, copy, theme, language switch) are labelled in English only; labels that read as part of the
      // document (tabs, legends, change states) follow the document language. A missing language shows English,
      // then the first document language.
      const pick = (text, lang) => text[lang] ?? text.en ?? text[languages[0]] ?? Object.values(text)[0];
      const isText = value => value && typeof value === "object" && !(value instanceof Node) && !Array.isArray(value);
      const SVG = "http://www.w3.org/2000/svg";
      const icons = {
        file: ["M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z", "M14 2v6h6M8 13h8m-8 4h6"],
        sun: ["M12 12m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0", "M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"],
        moon: ["M20.99 13.6a9 9 0 0 1-10.59-10.59A9 9 0 1 0 20.99 13.6Z"],
        chevron: ["m9 18 6-6-6-6"],
        arrow: ["M5 12h14m-7-7 7 7-7 7"],
        plus: ["M5 12h14M12 5v14"],
        minus: ["M5 12h14"],
        maximize: ["M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3m0 8v3a2 2 0 0 1-2 2h-3m-8 0H5a2 2 0 0 1-2-2v-3"],
        diamond: ["M12 2.8 21.2 12 12 21.2 2.8 12Z"],
        copy: ["M8 8h11a2 2 0 0 1 2 2v11a0 0 0 0 1 0 0H10a2 2 0 0 1-2-2Zm5-5H5a2 2 0 0 0-2 2v8"]
      };
      const ariaTranslations = [];

      function icon(name) {
        const svg = document.createElementNS(SVG, "svg");
        svg.setAttribute("class", "icon");
        svg.setAttribute("viewBox", "0 0 24 24");
        svg.setAttribute("aria-hidden", "true");
        for (const d of icons[name]) {
          const path = document.createElementNS(SVG, "path");
          path.setAttribute("d", d);
          svg.append(path);
        }
        return svg;
      }

      function h(tag, attrs, ...children) {
        const el = document.createElement(tag);
        for (const [key, value] of Object.entries(attrs || {})) {
          if (value !== null && value !== undefined) el.setAttribute(key, value);
        }
        for (const child of children.flat(Infinity)) {
          if (child == null || typeof child === "boolean") continue;
          if (child instanceof Node || typeof child === "string" || typeof child === "number") {
            el.append(child);
          } else if (languages.length === 1) {
            el.append(h("span", { lang: languages[0] }, pick(child, languages[0])));
          } else {
            for (const lang of languages) el.append(h("span", { "data-copy": lang, lang }, pick(child, lang)));
          }
        }
        return el;
      }

      function named(el, name, tooltip = false) {
        ariaTranslations.push([el, name, tooltip]);
        return el;
      }

      const a = (id, label = id, cls = "ref") => h("a", { href: `#${id}`, class: cls }, label);
      const refs = (...ids) => h("div", { class: "refs" }, ids.flat().filter(Boolean).map(id => a(id)));
      const p = (...content) => h("p", null, content);
      const code = value => h("code", null, value);
      const pre = value => h("pre", { tabindex: 0 }, code(value));
      const jsonChanges = {
        new: { label: L("Добавляется", "Added") },
        changed: { label: L("Меняется", "Changed") },
        removed: { label: L("Удаляется", "Removed") }
      };

      function jsonLines(value, stateOf) {
        const lines = [];
        const walk = (item, depth, prefix, path, inherited, trailing) => {
          const state = stateOf(path) || inherited;
          const pad = "  ".repeat(depth);
          if (item === null || typeof item !== "object") {
            lines.push([pad + prefix + JSON.stringify(item) + trailing, state]);
            return;
          }
          const array = Array.isArray(item);
          const entries = array ? item.map((child, i) => [i, child]) : Object.entries(item);
          const [open, close] = array ? ["[", "]"] : ["{", "}"];
          if (!entries.length) {
            lines.push([pad + prefix + open + close + trailing, state]);
            return;
          }
          lines.push([pad + prefix + open, state]);
          entries.forEach(([key, child], i) => walk(child, depth + 1, array ? "" : `${JSON.stringify(key)}: `,
            [...path, key], state, i < entries.length - 1 ? "," : ""));
          lines.push([pad + close + trailing, state]);
        };
        walk(value, 0, "", [], undefined, "");
        return lines;
      }

      const jsonPre = lines => h("pre", { tabindex: 0 }, h("code", null, lines.map(([text, state]) =>
        h("span", { class: state ? `json-line change-${state}` : "json-line" }, text))));

      const jsonLegend = (...groups) => {
        const used = Object.keys(jsonChanges).filter(state => groups.some(lines => lines.some(([, lineState]) => lineState === state)));
        return h("div", { class: "json-legend" }, used.map(state => pill(jsonChanges[state].label, `change-${state}`)));
      };

      function json(value, changes) {
        if (!changes) return pre(JSON.stringify(value, null, 2));
        const rules = Object.entries(changes).map(([path, state]) => {
          if (!jsonChanges[state]) throw new Error(`Unknown JSON change state "${state}" for ${path}`);
          return { parts: path.match(/[^.[\]]+/g) || [], state };
        });
        const matches = (rule, path) => rule.parts.length === path.length
          && rule.parts.every((part, i) => part === "*" || part === String(path[i]));
        const lines = jsonLines(value, path => rules.find(rule => matches(rule, path))?.state);
        return h("div", { class: "json-diff" }, jsonLegend(lines), jsonPre(lines));
      }

      function jsonDiff(before, after) {
        const left = new Map();
        const right = new Map();
        const key = path => JSON.stringify(path);
        const kind = item => item === null ? "null" : Array.isArray(item) ? "array" : typeof item;
        const compare = (was, will, path) => {
          if (kind(was) !== kind(will) || (kind(was) !== "object" && kind(was) !== "array")) {
            if (JSON.stringify(was) !== JSON.stringify(will)) {
              left.set(key(path), "changed");
              right.set(key(path), "changed");
            }
            return;
          }
          const keys = kind(was) === "array"
            ? Array.from({ length: Math.max(was.length, will.length) }, (_, i) => i)
            : [...new Set([...Object.keys(was), ...Object.keys(will)])];
          for (const child of keys) {
            const childPath = [...path, child];
            if (!(child in was)) right.set(key(childPath), "new");
            else if (!(child in will)) left.set(key(childPath), "removed");
            else compare(was[child], will[child], childPath);
          }
        };
        compare(before, after, []);
        const wasLines = jsonLines(before, path => left.get(key(path)));
        const willLines = jsonLines(after, path => right.get(key(path)));
        const side = (title, lines) => h("div", { class: "json-side" }, h("div", { class: "json-side-title" }, title), jsonPre(lines));
        return h("div", { class: "json-diff" }, jsonLegend(wasLines, willLines),
          h("div", { class: "json-compare" }, side(L("Сейчас", "Now"), wasLines), side(L("Станет", "After the change"), willLines)));
      }

      const pill = (label, tone = "") => h("span", { class: `pill ${tone}` }, label);
      const mono = value => h("span", { class: "mono" }, value);
      const subheading = title => h("h4", { class: "subheading" }, title);
      const list = entries => h("ul", null, entries.map(entry => h("li", null, entry)));
      const note = (text, tone = "") => h("div", { class: `note ${tone}` }, p(text));
      const block = (id, title, ...content) => h("section", { id, class: "block" }, h("h3", null, title), content);
      const pairs = rows => h("dl", { class: "pair-list" }, rows.map(([term, description]) => [h("dt", null, term), h("dd", null, description)]));

      const copyOf = content => content instanceof Node ? content.cloneNode(true) : Array.isArray(content) ? content.map(copyOf) : content;

      // On a phone, a table of three or more columns shows each row as a card, so every cell carries its column name.
      function table(cols, rows, label) {
        const stacks = cols.length > 2;
        const inner = h("table", null,
          h("thead", null, h("tr", null, cols.map(col => h("th", { scope: "col" }, col)))),
          h("tbody", null, rows.map(row => {
            const { id, cells } = Array.isArray(row) ? { cells: row } : row;
            return h("tr", { id }, cells.map((cell, i) => h("td", null, stacks && cols[i] && h("span", { class: "cell-label" }, copyOf(cols[i])), cell)));
          })));
        return named(h("div", { class: stacks ? "table-scroll stacks" : "table-scroll", tabindex: 0, role: "region" }, inner), label);
      }

      function detail(id, title, ...content) {
        return h("details", { id },
          h("summary", { class: "detail-title" }, id && mono(id), title, icon("chevron")),
          h("div", { class: "detail-body" }, content));
      }

      function diagram(nodes, caption) {
        const steps = h("ol", { class: "diagram-flow", style: `--nodes: ${nodes.length}` }, nodes.map(({ title, text, target, edge }) =>
          h("li", null,
            h("div", { class: "node" }, h("b", null, target ? a(target, title, "") : title), h("div", { class: "small muted" }, text)),
            edge && h("div", { class: "edge" }, edge, icon("arrow")))));
        return h("figure", { class: "diagram" }, steps, h("figcaption", null, caption));
      }

      function shape(tag, attrs, ...content) {
        const el = document.createElementNS(SVG, tag);
        for (const [key, value] of Object.entries(attrs || {})) el.setAttribute(key, value);
        for (const child of content) el.append(child);
        return el;
      }

      function svgText(text, x, y, tone = "") {
        const label = shape("text", { x, y, "text-anchor": "middle", class: tone });
        if (typeof text === "string") label.textContent = text;
        else for (const lang of languages) label.append(shape("tspan", { "data-copy": lang, lang }, pick(text, lang)));
        return label;
      }

      function place(el, x, y, width, height) {
        el.style.left = `${x}px`;
        el.style.top = `${y}px`;
        if (width !== undefined) el.style.width = `${width}px`;
        if (height !== undefined) el.style.height = `${height}px`;
        return el;
      }

      // Cross-tab links to ERD entries select the corresponding item before scrolling.
      const diagramAnchors = new Map();

      function graphViewer({ id, title, caption, geometry, legend, kind }, scene, inspector) {
        const extent = h("div", { class: "graph-extent" }, scene);
        const viewport = named(h("div", { class: "graph-viewport", tabindex: 0, role: "region" }, extent), title);
        const control = (glyph, name) => named(h("button", { type: "button" }, icon(glyph)), name, true);
        const minus = control("minus", "Zoom out");
        const plus = control("plus", "Zoom in");
        const fit = control("maximize", "Fit diagram");
        const scaleLabel = named(h("output", { class: "mono" }, "100%"), "Diagram scale");
        const controls = named(h("div", { class: "graph-tools", role: "group" }, minus, scaleLabel, plus, fit), "Zoom and overview");
        let current, zoom = 1, zoomMode = "read", drag, pinch, gestureScale = 1;

        function resize(newZoom, anchor) {
          const vw = viewport.clientWidth, vh = viewport.clientHeight;
          if (!vw || !vh) return;
          const g = geometry(vw);
          const changed = !current || current.width !== g.width || current.height !== g.height;
          const previousZoom = zoom;
          const previousBounds = anchor && !changed && extent.getBoundingClientRect();
          const cx = changed ? (g.focusX ?? g.width / 2) : (viewport.scrollLeft + vw / 2) / zoom;
          const cy = changed ? 0 : (viewport.scrollTop + vh / 2) / zoom;
          const widthScale = vw / g.width;
          const heightLimit = Math.floor(parseFloat(getComputedStyle(viewport).maxHeight));
          const fitScale = Math.min(2, widthScale, heightLimit / g.height);
          if (zoomMode === "fit") zoom = fitScale;
          else if (zoomMode === "read") zoom = Math.min(1.4, Math.max(.86, widthScale), Math.max(1, fitScale));
          else if (newZoom !== undefined) zoom = Math.max(.25, Math.min(2, newZoom));
          if (changed) g.arrange?.();
          current = g;
          scene.style.width = `${g.width}px`;
          scene.style.height = `${g.height}px`;
          scene.style.transform = `scale(${zoom})`;
          extent.style.width = `${Math.ceil(g.width * zoom)}px`;
          extent.style.height = `${Math.ceil(g.height * zoom)}px`;
          viewport.style.setProperty("--diagram-height", extent.style.height);
          if (previousBounds) {
            const bounds = extent.getBoundingClientRect();
            const factor = zoom / previousZoom;
            viewport.scrollLeft += (anchor.clientX - previousBounds.left) * factor + bounds.left - anchor.clientX;
            viewport.scrollTop += (anchor.clientY - previousBounds.top) * factor + bounds.top - anchor.clientY;
          } else {
            viewport.scrollLeft = cx * zoom - viewport.clientWidth / 2;
            viewport.scrollTop = cy * zoom - viewport.clientHeight / 2;
          }
          scaleLabel.value = `${Math.round(zoom * 100)}%`;
          minus.disabled = zoom <= .251;
          plus.disabled = zoom >= 1.999;
          fit.setAttribute("aria-pressed", String(zoomMode === "fit"));
        }

        function adjust(factor, anchor) {
          zoomMode = "manual";
          resize(zoom * factor, anchor);
        }

        minus.addEventListener("click", () => adjust(.8));
        plus.addEventListener("click", () => adjust(1.25));
        fit.addEventListener("click", () => { zoomMode = "fit"; resize(); });
        new ResizeObserver(() => resize()).observe(viewport);

        // Chromium-style trackpad pinch arrives as Ctrl+wheel.
        viewport.addEventListener("wheel", event => {
          if (!event.ctrlKey && !event.metaKey) return;
          event.preventDefault();
          const mode = event.deltaMode;
          const unit = mode === WheelEvent.DOM_DELTA_LINE ? 16 : mode === WheelEvent.DOM_DELTA_PAGE ? viewport.clientHeight : 1;
          if (!event.deltaY) return;
          const step = Math.max(-.25, Math.min(.25, -event.deltaY * unit / 100));
          adjust(Math.exp(step), event);
        }, { passive: false });

        // Two fingers zoom the diagram, one finger scrolls it.
        const spread = ([one, two]) => ({
          distance: Math.hypot(one.clientX - two.clientX, one.clientY - two.clientY),
          clientX: (one.clientX + two.clientX) / 2, clientY: (one.clientY + two.clientY) / 2
        });
        viewport.addEventListener("touchstart", event => {
          pinch = event.touches.length === 2 ? spread(event.touches) : null;
          if (pinch) event.preventDefault();
        }, { passive: false });
        viewport.addEventListener("touchmove", event => {
          if (!pinch || event.touches.length !== 2) return;
          event.preventDefault();
          const next = spread(event.touches);
          if (pinch.distance && next.distance) adjust(next.distance / pinch.distance, next);
          viewport.scrollLeft += pinch.clientX - next.clientX;
          viewport.scrollTop += pinch.clientY - next.clientY;
          pinch = next;
        }, { passive: false });
        for (const type of ["touchend", "touchcancel"]) viewport.addEventListener(type, () => { pinch = null; });

        // Desktop Safari supplies a cumulative scale instead of wheel deltas; on iOS the touch handlers above do the work.
        viewport.addEventListener("gesturestart", event => {
          event.preventDefault();
          gestureScale = 1;
        }, { passive: false });
        viewport.addEventListener("gesturechange", event => {
          event.preventDefault();
          if (pinch || !Number.isFinite(event.scale) || event.scale <= 0) return;
          const anchor = Number.isFinite(event.clientX) && Number.isFinite(event.clientY) ? event : undefined;
          adjust(event.scale / gestureScale, anchor);
          gestureScale = event.scale;
        }, { passive: false });
        viewport.addEventListener("gestureend", event => event.preventDefault(), { passive: false });

        viewport.addEventListener("pointerdown", event => {
          if (event.pointerType !== "mouse" || event.button !== 0 || event.target.closest("button, a")) return;
          if (viewport.scrollWidth <= viewport.clientWidth && viewport.scrollHeight <= viewport.clientHeight) return;
          drag = { x: event.clientX, y: event.clientY, left: viewport.scrollLeft, top: viewport.scrollTop };
          viewport.setPointerCapture(event.pointerId);
          viewport.classList.add("is-panning");
        });
        viewport.addEventListener("pointermove", event => {
          if (!drag) return;
          viewport.scrollLeft = drag.left + drag.x - event.clientX;
          viewport.scrollTop = drag.top + drag.y - event.clientY;
        });
        for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) viewport.addEventListener(type, () => {
          drag = null;
          viewport.classList.remove("is-panning");
        });

        return h("figure", { class: "graph", id: `graph-${id}` },
          h("div", { class: "graph-bar" }, legend, controls),
          h("div", { class: `graph-workspace ${kind}` }, viewport, inspector),
          h("figcaption", null, caption));
      }

      function copySql(text) {
        const source = pre(text);
        const status = h("span", { role: "status", class: "small muted" });
        const button = h("button", { type: "button" }, icon("copy"), "Copy SQL");
        button.addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(text);
            status.replaceChildren(h("span", null, "Copied"));
          } catch {
            const selection = getSelection();
            const range = document.createRange();
            range.selectNodeContents(source);
            selection.removeAllRanges();
            selection.addRange(range);
            status.replaceChildren(h("span", null, "SQL selected"));
          }
        });
        return h("div", null, h("div", { class: "sql-tools" }, button, status), source);
      }

      const root = document.documentElement;
      const strong = (...content) => h("strong", null, content);
      const muted = (...content) => h("span", { class: "small muted" }, content);
      const group = (...content) => h("div", null, content);
      const ref = (id, label = id) => a(id, label);
      const link = (id, label = id) => a(id, label, "");
      const ordered = entries => h("ol", null, entries.map(entry => h("li", null, entry)));
      const tags = (...items) => h("div", { class: "step-meta" }, items);
      const files = entries => h("ul", { class: "files" }, entries.map(([path, text]) => h("li", null, code(path), muted(text))));
      const timeline = hops => h("ol", { class: "timeline" }, hops.map(([title, copy]) => h("li", null, h("h4", null, title), p(copy))));
      const split = (...columns) => h("div", { class: "split" }, columns.map(([title, ...content]) => h("div", null, h("h4", null, title), content)));
      const questions = rows => h("div", { class: "q-list" }, rows.map(({ id, title, kind, answer, refs: links = [] }) =>
        h("article", { id, class: "q-item" }, mono(id), h("div", null, h("h4", null, title), p(muted(kind), " · ", answer), refs(links)))));
      const routeLine = ({ id, method, path }, showRef) => h("div", { class: "route" }, pill(method, method === "GET" ? "blue" : "teal"), code(path), showRef && a(id));
      const migration = (id, name, sql) => h("section", { id, class: "sql-migration" }, subheading(code(name)), copySql(sql));
      const data = id => JSON.parse(document.querySelector(`script[type="application/json"]#${CSS.escape(id)}`).textContent);

      function flowGraph(model, caption) {
        const width = 944, nodeWidth = 244, nodeHeight = 76;
        const positions = new Map(model.nodes.map(node => [node.id, { ...node, x: 22 + node.col * 328 }]));
        const scene = h("div", { class: "graph-scene" });
        const inspector = named(h("aside", { id: `${model.id}-inspector`, class: "graph-inspector", "aria-live": "polite" }), model.name);
        const svg = shape("svg", { class: "graph-svg", viewBox: `0 0 ${width} ${model.height}`, "aria-hidden": "true" });
        const markerId = tone => `marker-${model.id}-${tone || "default"}`;
        svg.append(shape("defs", {}, ...["", "failure", "retry"].map(tone => shape("marker", {
          id: markerId(tone), viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse"
        }, shape("path", { class: `graph-arrow ${tone}`, d: "M0 0 L10 5 L0 10 Z" })))));

        function port(ref) {
          const [id, token] = ref.split(".");
          const { x, y } = positions.get(id);
          const offset = Number(token.slice(1));
          if (token[0] === "l") return [x, y + nodeHeight / 2 + offset];
          if (token[0] === "r") return [x + nodeWidth, y + nodeHeight / 2 + offset];
          return [x + nodeWidth / 2 + offset, y + (token[0] === "b" ? nodeHeight : 0)];
        }

        const lines = model.edges.map(([from, to, text, tone = "", corners = [], labelAt]) => {
          const [x0, y0] = port(from), [x1, y1] = port(to);
          const d = [[x0, y0], ...corners, [x1, y1]].map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(" ");
          const path = shape("path", { class: `graph-edge ${tone}`, d, "marker-end": `url(#${markerId(tone)})` });
          const [lx, ly] = labelAt || (x0 === x1 ? [x0 + 24, (y0 + y1) / 2 + 4] : [(x0 + x1) / 2, y0 - 8]);
          return { path, text: text && svgText(text, lx, ly, tone), ends: [from.split(".")[0], to.split(".")[0]] };
        });
        svg.append(...lines.map(line => line.path), ...lines.flatMap(line => line.text ? [line.text] : []));

        function inspect(node) {
          for (const { id, button } of positions.values()) button.setAttribute("aria-pressed", String(id === node.id));
          for (const line of lines) line.path.classList.toggle("is-related", line.ends.includes(node.id));
          inspector.replaceChildren(
            h("div", { class: "inspector-kicker" }, mono(model.id), h("span", { class: "small muted" }, node.hint)),
            h("h4", null, node.title), p(node.body), refs(node.refs));
        }

        const buttons = [...positions.values()].map(node => {
          node.button = place(h("button", { type: "button", class: `map-node ${node.kind}`, "aria-controls": inspector.id, "data-node": node.id },
            h("span", { class: "map-title" }, node.kind === "decision" && icon("diamond"), h("span", null, node.title)),
            h("span", { class: "map-hint" }, node.hint)), node.x, node.y, nodeWidth, nodeHeight);
          node.button.addEventListener("click", () => inspect(node));
          return node.button;
        });
        scene.append(svg, ...buttons);
        inspect(positions.get(model.nodes[0].id));

        const legend = h("div", { class: "graph-legend" },
          [["decision", L("Условие", "Decision")], ["failure", L("Отказ", "Failure")], ["retry", L("Повтор", "Retry")]].map(([kind, title]) =>
            h("span", { class: "legend-item" }, h("span", { class: `legend-mark ${kind}`, "aria-hidden": "true" }), title)));
        return graphViewer({ id: model.id, title: model.name, caption, geometry: () => ({ width, height: model.height, focusX: positions.get(model.nodes[0].id).x + nodeWidth / 2 }),
          legend, kind: "flow-graph" }, scene, inspector);
      }

      function contractCards(sectionId, entries) {
        const title = L("Карточки контрактов", "Contract cards");
        const cards = entries.map(({ id, title, method, path, body }) => ({
          link: a(id, title, ""),
          view: h("article", { id, class: "ticket-contract-card", hidden: "" }, h("h4", null, title),
            method && h("div", { class: "ticket-contract-header" }, h("div", { class: "route-line" },
              h("span", { class: "method" }, method), code(path))),
            h("div", { class: "ticket-contract-body" }, body))
        }));
        const rail = named(h("nav", { class: "ticket-contract-list" }, cards.map(card => card.link)), title);
        const reader = h("div", { class: "ticket-contract-reader" }, cards.map(card => card.view));
        function select(card) {
          for (const item of cards) {
            item.view.hidden = item !== card;
            if (item === card) item.link.setAttribute("aria-current", "location");
            else item.link.removeAttribute("aria-current");
          }
          return card.view;
        }
        select(cards[0]);
        for (const card of cards) {
          diagramAnchors.set(card.view.id, () => select(card));
          for (const child of card.view.querySelectorAll("[id]")) {
            diagramAnchors.set(child.id, () => { select(card); return child; });
          }
        }
        return block(sectionId, title, h("div", { class: "ticket-contracts" }, rail, reader));
      }

      // The heading is a title, or { id, title } when other sections link to this one.
      const contractExchange = (heading, ...content) =>
        h("section", { id: heading.title ? heading.id : null, class: "exchange-side" }, h("h4", null, heading.title || heading), content);

      function contractVariant(title, open, ...content) {
        const variant = detail(null, title, ...content);
        variant.open = open;
        return variant;
      }

      const dbKey = key => h("span", { class: `db-key ${key.toLowerCase()}` }, key);

      // A table, field or relation in a schema diagram may carry the change it makes: "new", "changed" or "removed".
      // Anything without a state is unchanged context and fades back once the diagram shows a change.
      const schemaChanges = {
        new: { mark: "+", label: L("Добавляется", "Added") },
        changed: { mark: "~", label: L("Меняется", "Changed") },
        removed: { mark: "−", label: L("Удаляется", "Removed") }
      };
      const fieldState = field => Array.isArray(field) ? field[5] : undefined;
      const changeClass = state => schemaChanges[state] ? `change-${state}` : "";
      const changeMark = state => schemaChanges[state] ? h("span", { class: `erd-change change-${state}`, "aria-hidden": "true" }, schemaChanges[state].mark) : null;
      const changePill = state => schemaChanges[state] ? h("span", { class: `pill change-${state}` }, schemaChanges[state].label) : null;

      // A table carries its x, y and width; a relation carries the polyline from its "one" end to its "many" end.
      function erdExplorer({ id = "erd", title, caption, width, height, selected, tables, relations = [], fieldRefs = [] }) {
        const inspector = named(h("aside", { class: "graph-inspector", id: `${id}-inspector`, "aria-live": "polite" }), "Selected schema item");
        const scene = h("div", { class: "graph-scene" });
        const svg = shape("svg", { class: "graph-svg", viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
        const entries = new Map();
        const paired = new Map();
        for (const relation of relations) {
          for (const pair of relation.pairs) {
            for (const fieldId of pair) {
              const links = paired.get(fieldId) || { relations: [], fields: [] };
              links.relations.push(relation.id);
              links.fields.push(...pair.filter(other => other !== fieldId));
              paired.set(fieldId, links);
            }
          }
        }

        function select(entryId) {
          const item = entries.get(entryId);
          const fields = item.relation ? item.relation.pairs.flat() : paired.get(entryId)?.fields || [];
          const active = item.relation ? [item.relation.id] : paired.get(entryId)?.relations || [];
          const inspected = item.relation ? fields.map(fieldId => fieldId.split(".")[0]) : [item.tableId];
          for (const [key, entry] of entries) {
            entry.button.setAttribute("aria-pressed", String(entry === item));
            entry.button.classList.toggle("is-related", entry !== item && fields.includes(key));
            entry.card?.classList.toggle("is-inspected", inspected.includes(entry.tableId));
          }
          for (const edge of svg.querySelectorAll(".erd-link")) edge.classList.toggle("is-related", active.includes(edge.dataset.relation));
          inspector.replaceChildren(...item.render());
        }

        function register(entryId, item) {
          entries.set(entryId, item);
          item.button.addEventListener("click", () => select(entryId));
          diagramAnchors.set(entryId, () => { select(entryId); return scene.closest(".block"); });
        }

        const changes = [...tables.map(entity => entity.state), ...tables.flatMap(entity => entity.fields.map(fieldState)), ...relations.map(relation => relation.state)]
          .filter(state => schemaChanges[state]);
        if (changes.length) scene.classList.add("has-changes");

        const cards = tables.map(entity => {
          const header = h("button", { type: "button", class: "erd-heading", id: entity.id, "aria-controls": inspector.id },
            h("b", null, changeMark(entity.state), entity.name), h("span", { class: "erd-status" }, entity.status));
          const card = place(h("article", { class: `erd-entity ${changeClass(entity.state)}` }, header), entity.x, entity.y, entity.width);
          register(entity.id, { button: header, tableId: entity.id, card, render: () => [
            h("div", { class: "inspector-kicker" }, mono(entity.id), changePill(entity.state), pill(entity.status, entity.tone)),
            h("h4", null, code(entity.name)), p(entity.about),
            h("ul", { class: "files small" }, (entity.constraints || []).map(key => h("li", null, code(key)))), refs(entity.refs || [])
          ] });
          for (const field of entity.fields) {
            const [column, type, keys, about, links = fieldRefs] = field;
            const state = fieldState(field);
            const fieldId = `${entity.id}.${column}`;
            const button = h("button", { type: "button", class: `erd-field ${changeClass(state)}`, id: fieldId, "aria-controls": inspector.id },
              h("span", { class: "erd-name" }, changeMark(state), column), h("span", { class: "erd-type" }, type), h("span", { class: "erd-keys" }, keys.map(dbKey)));
            card.append(button);
            register(fieldId, { button, tableId: entity.id, render: () => [
              h("div", { class: "inspector-kicker" }, mono(entity.name), changePill(state), keys.map(dbKey)),
              h("h4", null, code(column)), p(code(type)), p(about),
              refs(paired.get(fieldId)?.relations[0] || entity.id, links)
            ] });
          }
          return card;
        });

        const round = value => Math.round(value * 10) / 10;
        const heading = ([x0, y0], [x1, y1]) => [(x1 - x0) / Math.hypot(x1 - x0, y1 - y0), (y1 - y0) / Math.hypot(x1 - x0, y1 - y0)];
        const walk = ([x, y], [ux, uy], along, across = 0) => [round(x + ux * along - uy * across), round(y + uy * along + ux * across)];
        const trace = points => points.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(" ");

        const labels = relations.map(relation => {
          const { line, ends } = relation;
          const start = line[0], end = line.at(-1);
          const out = heading(start, line[1]), back = heading(end, line.at(-2));
          const fork = walk(end, back, 18);
          const d = [trace(line), trace([walk(start, out, 12, -8), walk(start, out, 12, 8)]),
            trace([fork, walk(end, back, 1, -9)]), trace([fork, walk(end, back, 1, 9)])].join(" ");
          svg.append(shape("path", { class: `erd-link ${changeClass(relation.state)}`, "data-relation": relation.id, d }));
          if (ends[1].startsWith("0")) {
            const [cx, cy] = walk(end, back, 26);
            svg.append(shape("circle", { class: "erd-link erd-dot", "data-relation": relation.id, cx, cy, r: 4.8 }));
          }
          svg.append(svgText(ends[0], ...walk(start, out, 14, 24), "erd-cardinality"), svgText(ends[1], ...walk(end, back, 19, -24), "erd-cardinality"));
          const [x, y] = relation.labelAt || [(start[0] + end[0]) / 2 - 22, (start[1] + end[1]) / 2 - 37];
          const button = named(place(h("button", { type: "button", id: relation.id, class: "erd-relation", "aria-controls": inspector.id }, relation.label || "FK"), x, y, 44),
            relation.name, true);
          register(relation.id, { button, relation, render: () => [
            h("div", { class: "inspector-kicker" }, mono(relation.id), changePill(relation.state), pill(ends.join(" : "), "blue")),
            h("h4", null, relation.title), ...(relation.summary ? [p(relation.summary)] : []), p(relation.about), refs(relation.refs || [])
          ] });
          return button;
        });
        scene.append(svg, ...cards, ...labels);
        select(selected || tables[0].id);

        const legend = h("div", { class: "graph-legend" },
          [["PK", L("Первичный", "Primary")], ["FK", L("Внешний", "Foreign")], ["UQ", L("Уникальный", "Unique")]].map(([key, name]) => h("span", { class: "legend-item" }, dbKey(key), name)),
          Object.keys(schemaChanges).filter(state => changes.includes(state)).map(state => h("span", { class: "legend-item" }, changePill(state))),
          changes.length ? h("span", { class: "legend-item erd-context-note" }, L("Бледное — без изменений, для контекста", "Faded — unchanged context")) : null);
        const first = tables.find(entity => entity.id === entries.get(selected || tables[0].id).tableId);
        return graphViewer({ id, kind: "erd", title, caption, legend, geometry: () => ({ width, height, focusX: first && first.x + first.width / 2 }) }, scene, inspector);
      }

      // The canonical ticket description is read as `## ` section headings, paragraphs, and flat `- ` lists.
      // Text before the first heading becomes an untitled section; a part missing in a language shows the first language.
      const reviewSections = description => description.split(/\n\n(?=## )/).map(section => {
        const [heading, ...groups] = section.split("\n\n");
        return heading.startsWith("## ") ? { title: heading.slice(3), groups } : { groups: [heading, ...groups] };
      });

      function reviewBullet(line, lang, titles) {
        const token = line.match(/^((?:REQ|TC|AC)-\d+) · /);
        const id = token?.[1];
        const start = token?.[0].length || 0;
        const linkGroup = line.match(/ \(((?:REQ|TC)-\d+(?:, (?:REQ|TC)-\d+)*)\)$/);
        const text = linkGroup ? line.slice(0, linkGroup.index) : line;
        const title = titles[id];
        const known = title && (isText(title) ? pick(title, lang) : title);
        const divider = known && text.startsWith(known + ": ", start)
          ? start + known.length : text.indexOf(": ", start);
        return {
          id,
          content: divider === -1 ? line : [
            h("strong", null, id && mono(id), id && " · ", text.slice(start, divider)),
            ": ", text.slice(divider + 2),
            linkGroup && [" (", linkGroup[1].split(", ").map((target, index) => [index ? ", " : "", a(target)]), ")"]
          ]
        };
      }

      let resetCopyStatus = () => {};
      function copyTaskTools(content) {
        const status = h("p", { role: "status", class: "ticket-copy-status" });
        const fallback = named(h("textarea", { class: "copy-fallback", readonly: "", hidden: "" }),
          "Text to copy");
        let revision = 0;
        resetCopyStatus = () => { revision++; status.replaceChildren(); fallback.hidden = true; fallback.value = ""; };

        function button(label, source) {
          const el = h("button", { type: "button" }, icon("copy"), label);
          el.addEventListener("click", async () => {
            resetCopyStatus();
            const requested = revision;
            const value = source(root.lang in content ? root.lang : languages[0]);
            try {
              await navigator.clipboard.writeText(value);
              if (requested === revision) status.replaceChildren(h("span", null, "Copied"));
            } catch {
              if (requested !== revision) return;
              fallback.hidden = false;
              fallback.value = value;
              fallback.focus();
              fallback.select();
              status.replaceChildren(h("span", null, "Text selected"));
            }
          });
          return el;
        }

        return h("div", null, h("div", { class: "ticket-copy" },
          button("Copy description", lang => content[lang].description),
          button("Copy title", lang => content[lang].title)), status, fallback);
      }

      // The first ticket tab: the exact title and description from the ticket-content block with both copy actions.
      // The block holds one `{ title, description }` per document language, keyed by language code.
      function taskPage({ sections = [], titles = {} } = {}) {
        const content = data("ticket-content");
        function render() {
          const parsed = Object.fromEntries(languages.map(lang => [lang, reviewSections((content[lang] || content[languages[0]]).description)]));
          const first = parsed[languages[0]];
          const each = make => Object.fromEntries(languages.map(lang => [lang, make(lang)]));
          return first.map((section, index) => block(sections[index] || `task-${index + 1}`,
            each(lang => parsed[lang][index]?.title || section.title || pick(L("Описание", "Description"), lang)),
            section.groups.map((group, groupIndex) => {
              const local = lang => parsed[lang][index]?.groups[groupIndex] || group;
              if (!group.startsWith("- ")) return p(each(local));
              return h("ul", null, group.split("\n").map((line, itemIndex) => {
                const bullets = languages.map(lang => [lang, reviewBullet((local(lang).split("\n")[itemIndex] || line).slice(2), lang, titles)]);
                const own = bullets[0][1];
                return h("li", { id: own.id?.startsWith("REQ-") ? own.id : null },
                  bullets.map(([lang, bullet]) => languages.length === 1
                    ? h("span", { lang }, bullet.content)
                    : h("span", { "data-copy": lang, lang }, bullet.content)));
              }));
            })));
        }
        return { id: "task", tab: L("Задача", "Task"), title: L("Описание задачи", "Task description"), tools: () => copyTaskTools(content), render };
      }

      // A brand pack adds a logo; html_shell.py stamps its name, position and caption choice on <html>.
      const brand = root.dataset.brand;
      const brandLogo = () => "brandLogo" in root.dataset ? h("span", { class: "brand-logo", role: "img", "aria-label": brand }) : null;
      const kinds = {
        spec: {
          doc: L("Спецификация", "Specification"),
          sections: L("Разделы спецификации", "Specification sections"),
          identity: family => [icon("file"), L("Спецификация", "Specification"), family && h("span", { class: "family" }, family)]
        },
        ticket: {
          doc: L("Описание задачи", "Ticket brief"),
          sections: L("Разделы задачи", "Ticket sections"),
          identity: () => [icon("file"), L("Описание задачи", "Ticket brief")]
        }
      };
      function identity(kind, family) {
        const logo = brandLogo();
        if (!logo || root.dataset.brandPosition === "end") return kind.identity(family);
        return [logo, root.dataset.brandCaption === "off" ? null : h("span", { class: "brand-caption" }, kind.doc, family && [" · ", family])];
      }
      const languageName = (lang, inLanguage) => {
        try { return new Intl.DisplayNames([inLanguage], { type: "language" }).of(lang) || lang; } catch { return lang; }
      };

      const storageKey = "spec-shell";
      const read = key => {
        try { return localStorage.getItem(`${storageKey}.${key}`); } catch { return null; }
      };
      const write = (key, value) => {
        try { localStorage.setItem(`${storageKey}.${key}`, value); } catch { /* File storage is optional. */ }
      };

      // Builds the whole page once: header with tabs and both switches, intro, one panel per page, footer.
      function mount({ id, status, title, summary, family, meta = [], pages, footer = [] }) {
        const kind = kinds[root.dataset.kind];
        const langButtons = languages.length < 2 ? [] : languages.map(lang => named(
          h("button", { type: "button", "data-lang": lang }, lang.split("-")[0].toUpperCase()),
          languageName(lang, "en"), true));
        const themeSwitch = named(
          h("button", { type: "button", class: "theme-switch", role: "switch", "aria-checked": "false" },
            h("span", { class: "switch-thumb" }), icon("sun"), icon("moon")),
          "Dark theme", true);

        const tabId = pageId => `tab-${pageId}`;
        const tabs = pages.map(page => h("button", { id: tabId(page.id), type: "button", role: "tab", "aria-controls": page.id, "aria-selected": "false", tabindex: -1 }, page.tab));
        const tablist = named(h("div", { class: "tablist", role: "tablist" }, tabs), kind.sections);
        const toolbar = h("header", { class: "toolbar" }, h("div", { class: "shell toolbar-inner" },
            h("div", { class: "identity" }, identity(kind, family)),
            tablist,
            h("div", { class: "controls" },
              langButtons.length ? named(h("div", { class: "lang-switch", role: "group" }, h("span", { class: "switch-thumb" }), langButtons), "Document language") : null,
              themeSwitch,
              root.dataset.brandPosition === "end" ? brandLogo() : null)));

        const panels = pages.map(page => {
          const parts = page.render();
          const indexName = L("В разделе", "In this section");
          const index = named(h("nav", { class: "index" }, h("div", { class: "index-title" }, indexName),
            h("ul", null, parts.map(part => h("li", null,
              a(part.id, [...part.firstElementChild.childNodes].map(node => node.cloneNode(true)), ""))))), indexName);
          return h("section", { class: "shell pane", id: page.id, role: "tabpanel", "aria-labelledby": tabId(page.id), tabindex: 0, hidden: "" },
            h("div", { class: "reader" }, h("header", { class: "panel-heading" }, h("h2", null, page.title), page.lead && p(page.lead)), page.tools?.(), index, parts));
        });

        document.body.append(
          a("main-content", "Skip to content", "skip"),
          toolbar,
          h("div", { class: "intro" }, h("div", { class: "shell intro-inner" },
            h("div", { class: "intro-line" }, mono(id), status),
            h("h1", null, title), p(summary),
            h("dl", { class: "meta" }, meta.map(([key, value]) => h("div", null, h("dt", null, key), h("dd", null, value)))))),
          h("main", { id: "main-content", tabindex: -1 }, panels),
          h("footer", { class: "bar-foot" }, h("div", { class: "shell" }, footer))
        );

        function setLanguage(lang) {
          resetCopyStatus();
          root.lang = lang;
          root.style.setProperty("--lang-index", String(Math.max(0, languages.indexOf(lang))));
          document.title = `${isText(title) ? pick(title, lang) : title} | ${pick(kind.doc, lang)}`;
          for (const [el, name, tooltip] of ariaTranslations) {
            const label = isText(name) ? pick(name, lang) : name;
            el.setAttribute("aria-label", label);
            if (tooltip) el.title = label;
          }
          for (const button of langButtons) button.setAttribute("aria-pressed", String(button.dataset.lang === lang));
          write("language", lang);
        }

        function setTheme(theme) {
          root.dataset.theme = theme;
          themeSwitch.setAttribute("aria-checked", String(theme === "dark"));
          write("theme", theme);
        }

        function readHash() {
          try { return decodeURIComponent(location.hash.slice(1)); } catch { return ""; }
        }

        function navigate(targetId, { update = false, replace = false, focus = false } = {}) {
          const target = document.getElementById(targetId || pages[0].id);
          const panel = target?.closest(".pane");
          if (!panel) return false;

          if (update && readHash() !== targetId) {
            const hash = `#${encodeURIComponent(targetId)}`;
            try { history[replace ? "replaceState" : "pushState"](null, "", hash); } catch { location.hash = hash; }
          }

          for (const item of panels) item.hidden = item !== panel;
          const selected = document.getElementById(tabId(panel.id));
          for (const tab of tabs) {
            tab.setAttribute("aria-selected", String(tab === selected));
            tab.tabIndex = tab === selected ? 0 : -1;
          }
          tablist.scrollLeft = selected.offsetLeft - tablist.offsetLeft - (tablist.clientWidth - selected.offsetWidth) / 2;
          const blockId = target.closest(".block")?.id;
          panel.querySelectorAll(".index a").forEach(anchor => {
            if (anchor.hash === `#${blockId}`) anchor.setAttribute("aria-current", "location");
            else anchor.removeAttribute("aria-current");
          });

          if (target !== panel) {
            for (let ancestor = target; ancestor !== panel; ancestor = ancestor.parentElement) {
              if (ancestor instanceof HTMLDetailsElement) ancestor.open = true;
            }
            const anchor = diagramAnchors.get(targetId)?.() || target;
            const destination = anchor instanceof HTMLDetailsElement ? anchor.querySelector("summary") : anchor;
            if (focus) {
              if (!destination.hasAttribute("tabindex") && !(destination instanceof HTMLElement && destination.matches("summary,a,button"))) {
                destination.tabIndex = -1;
              }
              destination.focus({ preventScroll: true });
            }
            anchor.scrollIntoView({ block: "start" });
          } else {
            if (focus) selected.focus({ preventScroll: true });
            if (target.getBoundingClientRect().top < toolbar.getBoundingClientRect().bottom - 1) target.scrollIntoView({ block: "start" });
          }
          return true;
        }

        // Fades the edge behind which more tabs are hidden.
        const markHiddenTabs = () => {
          tablist.classList.toggle("more-start", tablist.scrollLeft > 4);
          tablist.classList.toggle("more-end", tablist.scrollLeft + tablist.clientWidth < tablist.scrollWidth - 4);
        };
        tablist.addEventListener("scroll", markHiddenTabs, { passive: true });
        const tabSizes = new ResizeObserver(markHiddenTabs);
        for (const el of [tablist, ...tabs]) tabSizes.observe(el);

        for (const button of langButtons) button.addEventListener("click", () => setLanguage(button.dataset.lang));
        themeSwitch.addEventListener("click", () => setTheme(root.dataset.theme === "dark" ? "light" : "dark"));
        for (const tab of tabs) tab.addEventListener("click", () => navigate(tab.getAttribute("aria-controls"), { update: true, focus: true }));
        tablist.addEventListener("keydown", event => {
          const index = tabs.indexOf(event.target);
          const offset = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
          if (index < 0 || (offset === undefined && event.key !== "Home" && event.key !== "End")) return;
          event.preventDefault();
          const next = event.key === "Home" ? 0 : event.key === "End" ? tabs.length - 1 : (index + offset + tabs.length) % tabs.length;
          navigate(tabs[next].getAttribute("aria-controls"), { update: true, replace: true, focus: true });
        });

        document.addEventListener("click", event => {
          if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
          const anchor = event.target.closest("a[href^='#']");
          if (anchor && navigate(anchor.hash.slice(1), { update: true, focus: true })) event.preventDefault();
        });
        window.addEventListener("hashchange", () => navigate(readHash()));

        const savedLanguage = read("language");
        setLanguage(languages.includes(savedLanguage) ? savedLanguage : languages[0]);
        const savedTheme = read("theme");
        setTheme(savedTheme === "dark" ? "dark" : "light");
        if (!navigate(readHash())) navigate(pages[0].id);
      }

      // html_shell.py places the module of a document kind before the last statement; a module adds to `components`.
      const components = {
        L, p, strong, muted, code, pre, json, jsonDiff, mono, pill, ref, link, refs, list, ordered, pairs, table, note, subheading,
        block, group, split, tags, files, timeline, detail, diagram, questions, routeLine, flowGraph, erdExplorer,
        copySql, migration, contractCards, contractExchange, contractVariant, data, taskPage, mount
      };
      return Object.freeze(components);
    })();
