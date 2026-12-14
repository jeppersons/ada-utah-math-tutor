"""Tests for the deployable Ada agent. The Anthropic call is mocked;
no real key is used and nothing is spent."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ada_agent


class PromptTests(unittest.TestCase):
    def test_prompt_carries_soul_brain_and_ladder(self):
        prompt = ada_agent.build_system_prompt(shelf_docs=[], query="fractions")
        self.assertIn("everybody's favorite teacher", prompt)   # SOUL.md
        self.assertIn("ada-2026-12-13.3", prompt)               # BRAIN.md version
        self.assertIn("Socratic", prompt)
        self.assertIn("look-alike", prompt)

    def test_empty_shelf_says_not_loaded_yet(self):
        prompt = ada_agent.build_system_prompt(shelf_docs=[], query="4.NF.3")
        self.assertIn("not loaded yet", prompt)
        self.assertIn("do NOT invent", prompt)

    def test_loaded_shelf_is_cited(self):
        docs = [{"title": "Grade 4 Core Guide", "source": "https://example.test/g4.pdf",
                 "text": "Fractions with like denominators.", "path": "g4.md"}]
        prompt = ada_agent.build_system_prompt(shelf_docs=docs, query="fractions")
        self.assertIn("Grade 4 Core Guide", prompt)
        self.assertIn("https://example.test/g4.pdf", prompt)
        self.assertNotIn("EMPTY in this deployment", prompt)

    def test_opening_introduces_and_asks_name_grade(self):
        self.assertIn("I'm Ada", ada_agent.OPENING)
        self.assertIn("don't give answers", ada_agent.OPENING)
        self.assertIn("first name and grade", ada_agent.OPENING)


class ShelfTests(unittest.TestCase):
    def test_load_shelf_parses_headers_and_skips_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "README.md").write_text("not a document")
            sub = Path(tmp, "grade-4"); sub.mkdir()
            (sub / "fractions.md").write_text(
                "Title: Grade 4 Fractions\nSource: https://example.test/f.pdf\n\nBody.")
            docs = ada_agent.load_shelf(tmp)
            self.assertEqual(len(docs), 1)
            self.assertEqual(docs[0]["title"], "Grade 4 Fractions")
            self.assertEqual(docs[0]["source"], "https://example.test/f.pdf")

    def test_missing_shelf_dir_is_empty_not_error(self):
        self.assertEqual(ada_agent.load_shelf("/nonexistent-ada-shelf"), [])


class GraphicsTests(unittest.TestCase):
    def test_directive_expands_to_exact_count_svg(self):
        out = ada_agent.expand_graphics("Look: [[graphic:ten_frame:11]] How many?")
        self.assertEqual(out.count('class="dot"'), 11)
        self.assertIn("<desc>", out)

    def test_fraction_directive_equal_parts(self):
        out = ada_agent.expand_graphics("[[graphic:fraction_bar:3,4]]")
        self.assertEqual(out.count('class="part'), 4)
        self.assertEqual(out.count("part shaded"), 3)

    def test_bad_directive_never_draws_wrong_picture(self):
        out = ada_agent.expand_graphics("[[graphic:ten_frame:99]]")
        self.assertNotIn("<svg", out)
        self.assertIn("drawing unavailable", out)

    def test_heuristic_draws_only_on_explicit_ask(self):
        self.assertIn("<svg", ada_agent.heuristic_graphic("draw 3/4 for me"))
        self.assertEqual(ada_agent.heuristic_graphic("what is 3/4 + 1/4?"), "")


class SessionNotesTests(unittest.TestCase):
    def test_save_load_delete_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = ada_agent.SessionNotes(tmp)
            slug = ada_agent.student_slug("Maya", "4")
            self.assertIsNone(notes.load(slug))
            notes.record_turn(slug, "Maya", "4", "fractions?",
                              "This is 4.NF.3 — what does the bottom number tell us?")
            loaded = notes.load(slug)
            self.assertEqual(loaded["first_name"], "Maya")
            self.assertIn("4.NF.3", loaded["standards_touched"])
            self.assertEqual(len(loaded["sessions"][0]["turns"]), 1)
            self.assertTrue(notes.delete(slug))
            self.assertIsNone(notes.load(slug))
            self.assertFalse(notes.delete(slug))


class ModelCallTests(unittest.TestCase):
    def test_mocked_anthropic_call(self):
        seen = {}

        class FakeResponse(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False

        def fake_opener(request, timeout=0):
            seen["url"] = request.full_url
            seen["key"] = request.headers.get("X-api-key")
            seen["payload"] = json.loads(request.data.decode())
            body = json.dumps({"content": [
                {"type": "text", "text": "What do you notice first?"}]})
            return FakeResponse(body.encode())

        reply = ada_agent.call_anthropic(
            "system", [{"role": "user", "content": "help"}],
            api_key="test-key-not-real", opener=fake_opener)
        self.assertEqual(reply, "What do you notice first?")
        self.assertEqual(seen["key"], "test-key-not-real")
        self.assertEqual(seen["payload"]["system"], "system")

    def test_missing_key_is_plain_error(self):
        with self.assertRaises(RuntimeError):
            ada_agent.call_anthropic("s", [], api_key="")


if __name__ == "__main__":
    unittest.main()
