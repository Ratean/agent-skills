import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import review_report
from review_report import ReportError, build, html_shell, validate


SERVICE_BASE = """package demo;

public class Service {

    private final Client client;

    public String load(String id) {
        return client.get(id);
    }

    public void close() {
    }
}
"""
SERVICE_HEAD = SERVICE_BASE.replace(
    "        return client.get(id);\n",
    "        var value = client.get(id);\n        return value.trim();\n",
)
CLIENT = "package demo;\n\npublic class Client {\n\n    public String get(String id) {\n        return id;\n    }\n}\n"
LONG = "".join(f"line {number}\n" for number in range(1, 61))


def text(value):
    return {"ru": value, "en": value}


def finding(entry_id, places, **fields):
    return {"id": entry_id, "section": "main", "severity": "high", "title": text("Title"), "problem": text("Problem"), "at": places, **fields}


class ReviewReportTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, review_report, "LANGUAGES", review_report.LANGUAGES)
        review_report.LANGUAGES = ("ru", "en")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name).resolve()
        self.git("init", "-q", "-b", "main")
        self.write("src/Service.java", SERVICE_BASE)
        self.write("src/Client.java", CLIENT)
        self.write("src/Legacy.java", "class Legacy {\n    int old;\n}\n")
        self.write("docs/guide.md", LONG)
        self.commit("base")
        self.git("checkout", "-q", "-b", "feature")
        self.write("src/Service.java", SERVICE_HEAD)
        self.write("src/Fresh.java", "class Fresh<T> {\n    T value;\n}\n")
        self.git("rm", "-q", "src/Legacy.java")
        self.git("mv", "docs/guide.md", "docs/manual.md")
        self.write("docs/manual.md", LONG.replace("line 30\n", "line thirty\n"))
        self.commit("feature")

    def git(self, *arguments):
        identity = ["-c", "user.name=Reviewer", "-c", "user.email=reviewer@example.com"]
        return subprocess.run(["git", "-C", str(self.repo), *identity, *arguments], check=True, capture_output=True, text=True).stdout

    def write(self, path, content):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def review(self, findings, **fields):
        value = {
            "id": "DEMO-1", "title": text("Review"), "summary": text("Summary"), "reviewed": "2026-11-27",
            "change": {"base": "main", "head": "feature"}, "verdict": "changes" if findings else "clean",
            "conclusion": text("Conclusion"), "findings": findings,
        }
        value.update(fields)
        return value

    def built(self, review):
        self.write("spec/reviews/demo/review.json", json.dumps(review, ensure_ascii=False))
        target, _, code, self.marked = build(self.repo / "spec/reviews/demo/review.json", languages="ru,en")
        return target.read_text(encoding="utf-8"), code

    def problems(self, review):
        with self.assertRaises(ReportError) as raised:
            self.built(review)
        return raised.exception.problems

    def test_report_carries_the_change_and_excerpts_taken_from_git(self):
        document, code = self.built(self.review([
            finding("F-01", [{"file": "src/Service.java", "lines": [8, 9], "note": text("Here")}]),
            finding("F-02", [{"file": "src/Service.java", "lines": 8, "side": "old"}]),
            finding("F-03", [{"file": "src/Fresh.java", "lines": 2}, {"file": "src/Client.java", "lines": 6}]),
            finding("F-04", [{"file": "src/Legacy.java", "lines": 2, "side": "old"}]),
            finding("F-05", [{"file": "docs/manual.md", "lines": 30}]),
        ]))
        self.assertEqual(html_shell.problems("review", document), [])
        title, blocks, content = html_shell.owned_parts(document)
        self.assertEqual((title, [name for name, _ in blocks], content), ("Review | Code review", ["review", "review-code"], review_report.CONTENT))
        self.assertEqual(json.loads(blocks[1][1]), code)
        self.assertEqual(
            {key: code["range"][key] for key in ("base", "head", "commits", "workingTree")},
            {"base": "main", "head": "feature", "commits": 1, "workingTree": False},
        )
        self.assertEqual(code["range"]["headSha"], self.git("rev-parse", "--short", "feature").strip())

        files = {entry["path"]: entry for entry in code["files"]}
        facts = {path: (entry["status"], entry["added"], entry["removed"]) for path, entry in files.items()}
        self.assertEqual(facts, {
            "docs/manual.md": ("renamed", 1, 1), "src/Fresh.java": ("added", 3, 0), "src/Legacy.java": ("deleted", 0, 3),
            "src/Service.java": ("modified", 2, 1), "src/Client.java": ("unchanged", 0, 0),
        })
        self.assertEqual(files["docs/manual.md"]["previousPath"], "docs/guide.md")
        self.assertEqual(files["src/Service.java"]["excerpts"], [{
            "oldStart": 3, "newStart": 3, "context": "",
            "lines": [
                " public class Service {", " ", "     private final Client client;", " ", "     public String load(String id) {",
                "-        return client.get(id);", "+        var value = client.get(id);", "+        return value.trim();",
                "     }", " ", "     public void close() {", "     }", " }",
            ],
        }])
        self.assertEqual(files["src/Fresh.java"]["excerpts"], [{"oldStart": 0, "newStart": 1, "context": "", "lines": ["+class Fresh<T> {", "+    T value;", "+}"]}])
        self.assertEqual(files["src/Legacy.java"]["excerpts"][0]["lines"], ["-class Legacy {", "-    int old;", "-}"])
        self.assertEqual(files["src/Client.java"]["excerpts"][0]["lines"][5], "         return id;")
        manual = files["docs/manual.md"]["excerpts"][0]
        self.assertEqual((manual["oldStart"], manual["newStart"], manual["lines"][4:6]), (26, 26, ["-line 30", "+line thirty"]))
        self.assertEqual(self.marked[:3], [
            "F-01  Service.java:8-9  var value = client.get(id);", "F-02  Service.java:8  return client.get(id);", "F-03  Fresh.java:2  T value;",
        ])
        self.assertIn("class Fresh\\u003cT> {", document)
        self.assertNotIn("Fresh<T>", document)

    def test_excerpt_names_the_enclosing_declaration_and_nearby_places_share_one_excerpt(self):
        self.write("src/Deep.java", "class Deep {\n" + "    int field;\n" * 9 + "    void run() {\n        if (ready) {\n" + "            step();\n" * 12 + "        }\n    }\n}\n")
        self.commit("deep")
        _, code = self.built(self.review([
            finding("F-01", [{"file": "src/Deep.java", "lines": 22}]),
            finding("F-02", [{"file": "docs/manual.md", "lines": 5}, {"file": "docs/manual.md", "lines": 12}, {"file": "docs/manual.md", "lines": 50}]),
        ]))
        files = {entry["path"]: entry for entry in code["files"]}
        deep = files["src/Deep.java"]["excerpts"][0]
        self.assertEqual((deep["newStart"], deep["context"]), (17, "void run() {"))
        self.assertEqual([(part["newStart"], len(part["lines"])) for part in files["docs/manual.md"]["excerpts"]], [(1, 17), (45, 11)])

    def test_review_of_the_working_tree_includes_uncommitted_and_untracked_files(self):
        self.write("src/Client.java", CLIENT.replace("return id;", "return id.strip();"))
        self.write("src/Draft.java", "class Draft {\n}\n")
        review = self.review([finding("F-01", [{"file": "src/Client.java", "lines": 6}, {"file": "src/Draft.java", "lines": 1}])])
        del review["change"]["head"]
        _, code = self.built(review)
        files = {entry["path"]: entry for entry in code["files"]}
        self.assertEqual((code["range"]["head"], code["range"]["workingTree"]), ("feature", True))
        self.assertEqual((files["src/Client.java"]["status"], files["src/Draft.java"]["status"], files["src/Draft.java"]["added"]), ("modified", "added", 2))
        self.assertIn("+        return id.strip();", files["src/Client.java"]["excerpts"][0]["lines"])
        self.assertFalse(any(path.startswith("spec/reviews/demo/") for path in files))

    def test_places_outside_the_code_stop_the_build(self):
        found = self.problems(self.review([
            finding("F-01", [{"file": "src/Missing.java", "lines": 1}, {"file": "src/Service.java", "lines": [14, 15]}]),
            finding("F-02", [{"file": "src/Legacy.java", "lines": 1}, {"file": "docs/guide.md", "lines": 30}]),
        ]))
        self.assertEqual(len(found), 4)
        self.assertIn("F-01.at[1]: `src/Missing.java` is neither a file of the change nor a file at its head", found[0])
        self.assertIn("F-01.at[2]: line 15 does not exist on the new side", found[1])
        self.assertIn("F-02.at[1]: line 1 does not exist on the new side", found[2])
        self.assertIn("F-02.at[2]: `docs/guide.md` was renamed to `docs/manual.md`", found[3])
        self.assertFalse((self.repo / "spec/reviews/demo/review.html").exists())
        self.assertIn("git merge-base failed", self.problems(self.review([], change={"base": "no-such-branch", "head": "feature"}))[0])

    def test_review_fields_are_validated_before_any_git_call(self):
        valid = self.review(
            [finding("F-01", [{"file": "a.java", "lines": 1}], suggestion={"location": 1, "lines": ["x"]}),
             {"id": "R-01", "section": "risks", "severity": "risk", "title": "Risk", "problem": "Concern"}],
            checks=[{"name": text("Compilation"), "state": "passed"}], unchecked=["Load"],
            dod=[{"id": "AC-01", "state": "unmet", "text": "Condition", "evidence": "Code", "findings": ["F-01"]}],
        )
        self.assertEqual(validate(valid), [])

        def broken(change):
            value = copy.deepcopy(valid)
            change(value)
            return "\n".join(validate(value))

        cases = {
            "review: unknown field `findngs`": lambda v: v.update(findngs=[]),
            "review: `conclusion` is missing": lambda v: v.pop("conclusion"),
            "title: expected non-empty text": lambda v: v.update(title={"ru": "Заголовок"}),
            "summary: expected non-empty text": lambda v: v.update(summary={"ru": {"ru": "x"}, "en": "x"}),
            "reviewed: expected a date": lambda v: v.update(reviewed="27.11.2026"),
            "change.base: expected a Git revision name": lambda v: v["change"].update(base="--output=x"),
            "checks[1].state: expected one of passed, failed, skipped": lambda v: v["checks"][0].update(state="ok"),
            "F-01.severity: expected one of high, medium, low": lambda v: v["findings"][0].update(severity="critical"),
            "F-01.section: expected one of": lambda v: v["findings"][0].update(section="dod"),
            "R-01.severity: an entry of the `risks` section has severity `risk`": lambda v: v["findings"][1].update(severity="low"),
            "F-01: the id is used twice": lambda v: v["findings"][1].update(id="F-01"),
            "findings[1]: `id` must look like": lambda v: v["findings"][0].update(id="finding-1"),
            "F-01.at[1].lines: expected a line number or [first, last]": lambda v: v["findings"][0]["at"][0].update(lines=[5, 2]),
            "F-01.at[1].file: expected a path relative": lambda v: v["findings"][0]["at"][0].update(file="../secrets.txt"),
            "F-01.at[1]: unknown field `line`": lambda v: v["findings"][0]["at"][0].update(line=3),
            "F-01.suggestion.location: expected the 1-based number": lambda v: v["findings"][0]["suggestion"].update(location=2),
            "F-01.suggestion.location: a suggestion replaces lines of the new side": lambda v: v["findings"][0]["at"][0].update(side="old"),
            "AC-01.findings: `F-09` is not a finding": lambda v: v["dod"][0].update(findings=["F-09"]),
            "verdict: the findings and Definition of Done states give `changes`, not `clean`": lambda v: v.update(verdict="clean"),
            "verdict: the findings and Definition of Done states give `comments`, not `changes`": lambda v: (
                v["findings"][0].update(severity="low"), v["dod"][0].update(state="partial")),
        }
        for message, change in cases.items():
            with self.subTest(message=message):
                self.assertIn(message, broken(change))
        self.assertEqual(validate(self.review([valid["findings"][1]], verdict="clean")), [])
        self.write("spec/reviews/demo/review.json", '{"id": "A", "id": "B"}')
        with self.assertRaisesRegex(ReportError, "invalid JSON: duplicate JSON key"):
            build(self.repo / "spec/reviews/demo/review.json", languages="ru,en")


if __name__ == "__main__":
    unittest.main()
