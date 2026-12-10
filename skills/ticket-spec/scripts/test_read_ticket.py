import json
import unittest

from read_ticket import parse_languages, payload_hash, read_payloads


PAYLOADS = {
    "en": {"title": "Export", "description": "## Condition\n\nValue < limit.  \nKeep whitespace."},
    "pt-BR": {"title": "Exportação", "description": "## Condição\n\nValor < limite.  \nO espaço é mantido."},
}


def document(payload=PAYLOADS):
    source = json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c")
    return f'<script id="ticket-content" type="application/json">{source}</script>'.encode("utf-8")


class TicketReaderTests(unittest.TestCase):
    def test_extracts_exact_text_and_ignores_scripts_and_comments(self):
        before = b'<script>throw new Error("not executed");</script><!-- ' + document() + b' -->'
        self.assertEqual(read_payloads(before + document()), PAYLOADS)

    def test_rejects_ambiguous_or_invalid_content_block(self):
        samples = [
            b"",
            document() * 2,
            document().removesuffix(b"</script>"),
            document().replace(b"application/json", b"text/javascript"),
            document().replace(b'<script ', b'<script src="remote.js" '),
            document().replace(b'"pt-BR":', b'"en":', 1),
            document({}),
            document({"english": PAYLOADS["en"]}),
            document([PAYLOADS["en"]]),
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                with self.assertRaises(ValueError):
                    read_payloads(sample)

    def test_rejects_non_title_description_fields_and_invalid_values(self):
        for changes in ({"status": "private"}, {"title": "A\nB"}, {"title": " A "}, {"description": ""}, {"description": None}):
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    read_payloads(document({**PAYLOADS, "en": {**PAYLOADS["en"], **changes}}))

    def test_payload_hash_tracks_only_the_exact_version_and_language(self):
        payload = PAYLOADS["en"]
        expected = payload_hash("en", payload)
        self.assertEqual(payload_hash("en", read_payloads(b'<style></style>' + document())["en"]), expected)
        self.assertNotEqual(payload_hash("pt-BR", payload), expected)
        self.assertNotEqual(payload_hash("en", {**payload, "description": payload["description"] + "\n"}), expected)
        self.assertNotEqual(payload_hash("en", {**payload, "title": payload["title"] + "s"}), expected)

    def test_accepts_any_configured_languages_and_checks_the_expected_set(self):
        single = {"en": PAYLOADS["en"]}
        self.assertEqual(read_payloads(document(single)), single)
        self.assertEqual(read_payloads(document(), ["pt-BR", "en"]), PAYLOADS)
        for expected in (["en"], ["en", "pt-BR", "de"], ["en", "de"]):
            with self.subTest(expected=expected):
                with self.assertRaises(ValueError):
                    read_payloads(document(), expected)

    def test_parses_configured_language_lists(self):
        self.assertEqual(parse_languages("en, pt-BR"), ["en", "pt-BR"])
        for value in ("", "en,en", "en,english", "en;de"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_languages(value)


if __name__ == "__main__":
    unittest.main()
