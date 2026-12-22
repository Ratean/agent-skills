import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import html_shell
from html_shell import VARIANTS, Settings, load_brand, load_config, owned_parts, problems, render, settings_in


REAL_SHELL = html_shell.SHELL
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
BLOCK = ("spec-content", '\n{"steps": [{"id": "STEP-01", "note": "a \\u003c b"}]}\n  ')
CONTENT = '\n    "use strict";\n\n    const { L, mount } = ui;\n    mount({ id: "X-1", title: L({ en: "Title" }), pages: [] });\n  '


class HtmlShellTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        shell = Path(folder.name)
        (shell / "shell.css").write_text("    .shell { width: 100%; }\n", encoding="utf-8")
        (shell / "shell.js").write_text(f'    "use strict";\n    const ui = {{}};\n{html_shell.MODULE_SLOT}\n', encoding="utf-8")
        (shell / "review.css").write_text("    .finding { display: grid; }\n", encoding="utf-8")
        (shell / "review.js").write_text("      components.review = () => {};\n", encoding="utf-8")
        self.addCleanup(setattr, html_shell, "SHELL", REAL_SHELL)
        html_shell.SHELL = shell

    def document(self, variant="spec", title="Feature | Spec", blocks=(BLOCK,), content=CONTENT, settings=None):
        return render(variant, title, list(blocks), content, settings)

    def with_content(self, code):
        return self.document(content=CONTENT.replace("    mount(", f"    {code}\n    mount("))

    def test_conforming_document_passes_in_every_variant(self):
        for variant in VARIANTS:
            with self.subTest(variant=variant):
                self.assertEqual(problems(variant, self.document(variant)), [])

    def test_kind_module_joins_the_runtime_only_in_its_variant(self):
        module = f"      components.review = () => {{}};\n\n{html_shell.MODULE_SLOT}"
        for variant in VARIANTS:
            with self.subTest(variant=variant):
                document = self.document(variant)
                self.assertEqual(module in document, variant == "review")
                self.assertEqual(".finding { display: grid; }" in document, variant == "review")
        (html_shell.SHELL / "shell.js").write_text('    "use strict";\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "no single place for a kind module"):
            self.document("review")

    def test_stamping_restores_the_shell_and_keeps_the_owned_parts(self):
        brand = {"name": "Acme", "position": "start", "caption": True, "css": "    :root[data-brand] { --accent: #0047ab; }", "color": "0047ab", "logo": False}
        settings = Settings(("en", "de"), brand)
        original = self.document("ticket", content=CONTENT.replace('{ en: "Title" }', '{ en: "Title", de: "Titel" }'), settings=settings)
        edited = (
            original.replace("width: 100%", "width: 80rem")
            .replace("const ui = {};", "const ui = { custom: true };")
            .replace("</head>", "<style>.shell { color: red; }</style></head>")
            .replace("<body>", '<body style="zoom: 2">')
        )
        self.assertEqual(owned_parts(edited)[:2], ("Feature | Spec", [BLOCK]))
        self.assertEqual(settings_in(original), settings)
        self.assertEqual(render("ticket", *owned_parts(edited), settings_in(original)), original)
        self.assertEqual(problems("ticket", original), [])

    def test_reports_every_kind_of_change_outside_the_owned_parts(self):
        original = self.document()
        changes = {
            "style": original.replace("width: 100%", "width: 80rem"),
            "runtime": original.replace("const ui = {};", "const ui = { custom: true };"),
            "added style": original.replace("</head>", "<style>.shell { color: red; }</style></head>"),
            "added markup": original.replace("</body>", '<div style="color: red">x</div></body>'),
            "other variant": self.document("ticket"),
        }
        for name, document in changes.items():
            with self.subTest(change=name):
                found = problems("spec", document)
                self.assertEqual(len(found), 1)
                self.assertRegex(found[0], r"^line \d+: the shell differs")

    def test_rejects_scripts_it_cannot_classify(self):
        original = self.document()
        for extra in (
            "<script>alert(1)</script>",
            '<script src="https://example.com/x.js"></script>',
            '<script id="content">mount({});</script>',
            '<script type="application/json" id="remote" src="data.json"></script>',
        ):
            with self.subTest(extra=extra):
                found = problems("spec", original.replace("</body>", extra + "</body>"))
                self.assertEqual(len(found), 1)
                self.assertIn("neither a JSON data block", found[0])
        self.assertIn("no <script id=\"content\">", problems("spec", "<title>x</title>")[0])

    def test_content_reaches_the_page_only_through_ui(self):
        forbidden = {
            'document.body.append("x");': "document",
            "window.open();": "window",
            "fetch(url);": "fetch",
            'import("./x.js");': "import",
            'node.style.color = "red";': "style",
            'node.classList.add("wide");': "classList",
            "node.innerHTML = markup;": "innerHTML",
            'node?.setAttribute("class", "wide");': "setAttribute",
        }
        for code, name in forbidden.items():
            with self.subTest(code=code):
                found = problems("spec", self.with_content(code))
                self.assertEqual(len(found), 1)
                self.assertIn(f"uses `{name}`", found[0])
                self.assertTrue(found[0].startswith(f"line {self.with_content(code).split(chr(10)).index('    ' + code) + 1}:"))
        allowed = [
            'const text = L({ en: "import the style of a document" });',
            "// document.body is reached by the shell, never here",
            "/* window.fetch */",
            "const label = `${title.ru} document.style ${[1, 2].map(n => `window ${n}`).join()}`;",
            "const pattern = /document|window\\/style/.test(name) ? 1 / 2 : 3;",
            "const row = { style: 1, document: 2, fetch: 3 };",
            "const total = item.styles.length + fetchLimit + row.documentId;",
        ]
        for code in allowed:
            with self.subTest(code=code):
                self.assertEqual(problems("spec", self.with_content(code)), [])
        self.assertIn("break the surrounding HTML", problems("spec", self.with_content('const note = "<!-- hidden -->";'))[0])

    def test_validates_the_title_and_data_blocks(self):
        cases = {
            "must be one non-empty line": self.document(title=" "),
            "must be one non-empty line of plain": self.document(title="A <b>bold</b> title"),
            "invalid JSON": self.document(blocks=[("spec-content", "{")]),
            "duplicate JSON key": self.document(blocks=[("spec-content", '{"a": 1, "a": 2}')]),
            "as \\u003c": self.document(blocks=[("spec-content", '{"a": "x < y"}')]),
            "invalid or repeated": self.document(blocks=[BLOCK, BLOCK]),
            "id `1-content` is invalid": self.document(blocks=[("1-content", "{}")]),
        }
        for message, document in cases.items():
            with self.subTest(message=message):
                self.assertTrue(any(message in problem for problem in problems("spec", document)))

    def schema(self, tables, relations="[]"):
        return self.with_content(f"const erd = {{ id: \"erd\", tables: [{tables}], relations: {relations} }};")

    def test_every_erd_table_shows_its_change(self):
        new = '{ id: "T-new", name: "jobs", state: "new", fields: [["id", "uuid", ["PK"], L({ en: "" })]] }'
        changed = '{ id: "T-old", name: "accounts", state: "changed", fields: [["id", "uuid", ["PK"], L({ en: "" })], ["key", "text", [], L({ en: "" }), undefined, "new"]] }'
        helper = '{ id: "T-old", name: "accounts", state: "changed", fields: [field("key", "text", [], L({ en: "new" }), "new")] }'
        context = '{ id: "T-ctx", name: "owners", status: L({ en: "Existing" }), fields: [["id", "uuid", ["PK"], L({ en: "" })]] }'
        link = '[{ id: "R-1", pairs: [["T-ctx.id", "T-new.owner_id"]], line: [[0, 0], [1, 1]], ends: ["1", "0..N"] }]'
        passing = {
            "new and changed tables": self.schema(f"{new}, {changed}"),
            "field state from a helper": self.schema(helper),
            "computed state": self.schema('{ id: "T-x", name: "x", state: tableState, fields: [] }'),
            "unchanged context linked to a changed table": self.schema(f"{new}, {context}", link),
        }
        for name, document in passing.items():
            with self.subTest(case=name):
                self.assertEqual(problems("spec", document), [])
        failing = {
            "has no state": self.schema(f"{new}, {context}"),
            "none of its fields has a state": self.schema('{ id: "T-old", name: "accounts", state: "changed", fields: [["id", "uuid", ["PK"], L({ en: "new" })]] }'),
            "use new, changed or removed": self.schema('{ id: "T-x", name: "x", state: "added", fields: [] }'),
        }
        for message, document in failing.items():
            with self.subTest(message=message):
                found = problems("spec", document)
                self.assertEqual(len(found), 1, found)
                self.assertIn(message, found[0])
                self.assertRegex(found[0], r"^line \d+: ERD table `")

    @unittest.skipUnless(EXAMPLES.is_dir(), "approved examples are not installed next to the skills")
    def test_approved_examples_carry_the_real_shell(self):
        html_shell.SHELL = REAL_SHELL
        examples = {"spec": "backend-spec-example.html", "ticket": "ticket-spec-example.html", "review": "code-review-example.html"}
        for variant, name in examples.items():
            with self.subTest(example=name):
                self.assertEqual(problems(variant, (EXAMPLES / name).read_text(encoding="utf-8")), [])


class LanguageAndBrandTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        patcher = mock.patch.dict(os.environ, {"AGENT_SKILLS_CONFIG": str(self.root / "user" / "config.json"), "AGENT_SKILLS_BRANDS": ""})
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, path, value):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
        return path

    def test_defaults_without_any_configuration(self):
        config, sources, _, _ = load_config(self.root)
        self.assertEqual((config["languages"], config["brand"], config["design"]["tool"], sources), (["en"], None, "figma", []))

    def test_project_entries_and_project_file_override_the_user_file(self):
        project = self.root / "work" / "acme" / "service"
        project.mkdir(parents=True)
        self.write("user/config.json", {"languages": ["en", "ru"], "design": {"tool": "claude-design"},
                                        "projects": [{"match": str(self.root / "work" / "acme" / "**"), "brand": "acme"}]})
        config, _, _, _ = load_config(project)
        self.assertEqual((config["languages"], config["brand"], config["design"]["tool"]), (["en", "ru"], "acme", "claude-design"))
        self.write("work/acme/.agent-skills/config.json", {"languages": ["de"]})
        self.assertEqual(load_config(project)[0]["languages"], ["de"])
        self.assertEqual(load_config(self.root)[0]["brand"], None)

    def test_a_relative_brand_path_is_read_from_the_file_that_sets_it(self):
        self.write("work/.agent-skills/brands-here/acme/brand.json", {"name": "Acme"})
        self.write("work/.agent-skills/config.json", {"brand": "./brands-here/acme"})
        (self.root / "work" / "deep" / "er").mkdir(parents=True)
        config, _, user_file, project_file = load_config(self.root / "work" / "deep" / "er")
        self.assertEqual(Path(config["brand"]), (self.root / "work" / ".agent-skills" / "brands-here" / "acme").resolve())
        self.assertEqual(load_brand(html_shell.find_brand(config["brand"], user_file, project_file))["name"], "Acme")

    def test_invalid_languages_are_rejected(self):
        for value in ([], ["english"], ["en", "en"], "en; ru"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                html_shell.validate_languages(value)

    def test_brand_pack_becomes_scoped_css_with_an_embedded_logo(self):
        self.write("user/brands/acme/logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 30"><rect width="120" height="30"/></svg>')
        self.write("user/brands/acme/brand.json", {"name": "Acme", "logo": {"light": "logo.svg", "height": 24},
                                                   "colors": {"light": {"accent": "#123456"}, "dark": {"accent": "#abcdef"}}})
        brand = load_brand(html_shell.find_brand("acme", self.root / "user" / "config.json"))
        self.assertEqual((brand["name"], brand["color"], brand["logo"]), ("Acme", "123456", True))
        self.assertIn("--accent: #123456;", brand["css"])
        self.assertIn("aspect-ratio: 120 / 30", brand["css"])
        self.assertIn("data:image/svg+xml;base64,", brand["css"])
        self.write("user/brands/acme/brand.json", {"name": "Acme", "colors": {"light": {"acent": "#123456"}}})
        with self.assertRaisesRegex(ValueError, "unknown color token"):
            load_brand(self.root / "user" / "brands" / "acme")
        with self.assertRaisesRegex(ValueError, "not found"):
            html_shell.find_brand("missing", self.root / "user" / "config.json")

    def test_text_missing_a_document_language_is_reported(self):
        content = '\n    const { L, mount } = ui;\n    mount({ id: "X", title: L({ en: "Title", "pt-BR": "Título" }), summary: L({ en: "Only English" }), pages: [] });\n  '
        document = render("spec", "X", [], content, Settings(("en", "pt-BR")))
        found = problems("spec", document)
        self.assertEqual(len(found), 1, found)
        self.assertIn("text has no pt-BR", found[0])

    def test_two_argument_text_is_accepted_only_for_russian_and_english(self):
        content = '\n    const { L, mount } = ui;\n    mount({ id: "X", title: L("Заголовок", "Title"), pages: [] });\n  '
        self.assertEqual(problems("spec", render("spec", "X", [], content, Settings(("ru", "en")))), [])
        found = problems("spec", render("spec", "X", [], content, Settings(("en", "de"))))
        self.assertTrue(any("covers only Russian and English" in problem for problem in found), found)

    def test_two_argument_text_is_rejected_in_a_document_in_one_of_the_two_languages(self):
        content = '\n    const { L, mount } = ui;\n    mount({ id: "X", title: L("Заголовок", "Title"), pages: [] });\n  '
        for languages in (("en",), ("ru",)):
            found = problems("spec", render("spec", "X", [], content, Settings(languages)))
            self.assertTrue(any("covers only Russian and English" in problem for problem in found), (languages, found))

    def test_a_bare_brand_name_is_never_read_as_a_folder_in_the_working_directory(self):
        self.write("user/brands/acme/brand.json", {"name": "Acme"})
        (self.root / "cwd" / "acme").mkdir(parents=True)
        previous = os.getcwd()
        os.chdir(self.root / "cwd")
        self.addCleanup(os.chdir, previous)
        self.assertEqual(html_shell.find_brand("acme", self.root / "user" / "config.json"), self.root / "user" / "brands" / "acme")

    def test_restamping_keeps_the_document_languages_and_brand(self):
        document = self.root / "project" / "spec.html"
        document.parent.mkdir(parents=True)
        content = '\n    const { L, mount } = ui;\n    mount({ id: "X", title: L({ en: "T", ru: "Т" }), pages: [] });\n  '
        document.write_text(render("spec", "X", [], content, Settings(("en", "ru"))), encoding="utf-8")
        self.write("user/config.json", {"languages": ["de"]})
        with mock.patch("sys.argv", ["html_shell.py", "apply", "spec", str(document)]), mock.patch("builtins.print") as printed:
            html_shell.main()
        self.assertEqual(settings_in(document.read_text(encoding="utf-8")).languages, ("en", "ru"))
        self.assertIn("The configuration now says languages de", printed.call_args_list[0].args[0])

    def test_old_variant_names_still_work(self):
        self.assertEqual(render("backend", "X", [], CONTENT), render("spec", "X", [], CONTENT))
        self.assertEqual(render("unbranded", "X", [], CONTENT), render("ticket", "X", [], CONTENT))


if __name__ == "__main__":
    unittest.main()
