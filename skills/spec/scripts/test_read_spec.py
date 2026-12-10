import argparse
import json
from pathlib import Path
import unittest

from read_spec import current_state, outline, read_blocks, run, select


EXAMPLE = Path(__file__).resolve().parent / "../../spec-shell/examples/backend-spec-example.html"


LEDGER = {
    "state": {"status": "IN_PROGRESS", "nextQuestion": "Q-02"},
    "questions": [
        {"id": "Q-01", "status": "CONFIRMED", "answer": "Limite < 40 páginas"},
        {"id": "Q-02", "status": "AWAITING_ANSWER", "exactQuestion": "Is a backfill needed?"},
    ],
}
CONTENT = {
    "approval": {"revision": "r3", "state": "READY_FOR_APPROVAL"},
    "steps": [
        {"id": "STEP-01", "state": "COMPLETED", "substeps": [{"id": "01.1", "state": "COMPLETED"}]},
        {"id": "STEP-02", "substeps": [{"id": "02.1", "state": "IN_PROGRESS"}, {"id": "02.2"}]},
    ],
}


def block(block_id, payload):
    source = json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c")
    return f'<script type="application/json" id="{block_id}">{source}</script>'.encode("utf-8")


def document(ledger=LEDGER, content=CONTENT):
    return block("requirements-grill-record", ledger) + block("feature-content", content)


def command(name, **values):
    return argparse.Namespace(command=name, **values)


class SpecReaderTests(unittest.TestCase):
    def test_extracts_data_blocks_and_ignores_scripts_and_comments(self):
        noise = b'<script>throw new Error("not executed");</script><!-- ' + block("ignored", {}) + b" -->"
        blocks = read_blocks(noise + document())
        self.assertEqual(blocks, {"requirements-grill-record": LEDGER, "feature-content": CONTENT})

    def test_rejects_ambiguous_or_invalid_data_blocks(self):
        samples = [
            document() + block("feature-content", {}),
            document().removesuffix(b"</script>"),
            document().replace(b'id="feature-content"', b'src="remote.json" id="feature-content"'),
            document().replace(b' id="feature-content"', b""),
            block("feature-content", {}).replace(b"{}", b'{"a":1,"a":2}'),
            block("feature-content", {}).replace(b"{}", b"{"),
        ]
        for sample in samples:
            with self.subTest(sample=sample[-60:]):
                with self.assertRaises(ValueError):
                    read_blocks(sample)

    def test_state_reports_pending_question_approval_and_step_progress(self):
        state = current_state(read_blocks(document()))
        self.assertEqual(state["ledger_state"], LEDGER["state"])
        self.assertEqual(state["pending_questions"], [LEDGER["questions"][1]])
        self.assertEqual(state["approval"], {"feature-content": CONTENT["approval"]})
        self.assertEqual(
            state["steps"],
            [
                {"id": "STEP-01", "state": "COMPLETED", "substeps": [{"id": "01.1", "state": "COMPLETED"}]},
                {"id": "STEP-02", "substeps": [{"id": "02.1", "state": "IN_PROGRESS"}, {"id": "02.2"}]},
            ],
        )

    def test_state_tolerates_absent_optional_records_but_requires_the_ledger(self):
        state = current_state(read_blocks(block("requirements-grill-record", {})))
        self.assertEqual(state, {"ledger_state": None, "pending_questions": [], "approval": {}, "steps": []})
        with self.assertRaises(ValueError):
            current_state(read_blocks(block("feature-content", CONTENT)))

    def test_find_returns_each_record_with_its_block_and_path(self):
        matches = run(command("find", ids=["02.1", "Q-01"]), document())
        self.assertEqual(
            matches,
            [
                {"block": "requirements-grill-record", "path": "questions[0]", "value": LEDGER["questions"][0]},
                {"block": "feature-content", "path": "steps[1].substeps[0]", "value": {"id": "02.1", "state": "IN_PROGRESS"}},
            ],
        )
        with self.assertRaises(ValueError):
            run(command("find", ids=["STEP-01", "STEP-09"]), document())

    def test_get_and_outline_follow_a_path(self):
        self.assertEqual(run(command("get", block="feature-content", path="steps[1].substeps[1]"), document()), {"id": "02.2"})
        self.assertEqual(select(CONTENT, ""), CONTENT)
        self.assertEqual(
            outline(CONTENT, 2),
            {
                "approval": {"revision": "string[2]", "state": "string[18]"},
                "steps": {"length": 2, "first": "object[3]"},
            },
        )
        for path in ("steps[5]", "steps.missing", "steps[x]"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    run(command("get", block="feature-content", path=path), document())
        with self.assertRaises(ValueError):
            run(command("get", block="unknown", path=""), document())

    def test_default_command_lists_blocks_with_the_document_hash(self):
        listing = run(command(None), document())
        self.assertEqual(len(listing["html_sha256"]), 64)
        self.assertEqual(list(listing["blocks"]), ["requirements-grill-record", "feature-content"])
        self.assertEqual(listing["blocks"]["feature-content"]["outline"], {"approval": "object[2]", "steps": "array[2]"})


@unittest.skipUnless(EXAMPLE.is_file(), "the shipped spec example is absent")
class ShippedExampleTests(unittest.TestCase):
    def test_state_reads_the_ledger_approval_and_steps_of_the_shipped_example(self):
        state = run(command("state"), EXAMPLE.read_bytes())
        self.assertIn("nextQuestion", state["ledger_state"])
        self.assertEqual(len(state["approval"]), 1)
        self.assertIn("state", next(iter(state["approval"].values())))
        self.assertTrue(state["steps"])
        for step in state["steps"]:
            with self.subTest(step=step["id"]):
                self.assertIn("status", step)
                self.assertTrue(step["substeps"])
                self.assertTrue(all("status" in item for item in step["substeps"]))

    def test_find_returns_a_step_of_the_shipped_example(self):
        source = EXAMPLE.read_bytes()
        step_id = run(command("state"), source)["steps"][0]["id"]
        [match] = run(command("find", ids=[step_id]), source)
        self.assertEqual(match["value"]["id"], step_id)
        self.assertTrue(match["path"].startswith("steps["))


if __name__ == "__main__":
    unittest.main()
