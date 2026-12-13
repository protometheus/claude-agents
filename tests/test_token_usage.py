import contextlib
import importlib.util
import io
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")
GOLDEN = os.path.join(FIXTURES, "golden")

spec = importlib.util.spec_from_file_location("token_usage", os.path.join(HERE, "..", "scripts", "token_usage.py"))
tu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tu)


class TestRuns(unittest.TestCase):
    def test_full_suite(self):
        self.assertEqual(tu.test_runs("npm test"), ["full"])
        self.assertEqual(tu.test_runs("go test ./..."), ["full"])
        self.assertEqual(tu.test_runs("CI=1 python3 -m unittest"), ["full"])

    def test_targeted(self):
        self.assertEqual(tu.test_runs("pytest tests/test_a.py"), ["targeted"])
        self.assertEqual(tu.test_runs("node --test --test-name-pattern=foo"), ["targeted"])
        self.assertEqual(tu.test_runs("go test -run TestX ./..."), ["targeted"])

    def test_chained_commands(self):
        self.assertEqual(tu.test_runs("make build && npm test; pytest x.py"), ["full", "targeted"])

    def test_mentions_do_not_count(self):
        self.assertEqual(tu.test_runs("git commit -m 'run npm test'"), [])
        self.assertEqual(tu.test_runs("echo npm test"), [])
        self.assertEqual(tu.test_runs("gh pr create --body-file - <<'EOF'\nnpm test\nEOF"), [])
        self.assertEqual(tu.test_runs("npm test > out.log"), ["full"])


class TestHelpers(unittest.TestCase):
    def test_text_of(self):
        self.assertEqual(tu.text_of("abc"), ("abc", 0))
        self.assertEqual(tu.text_of(None), ("", 0))
        blocks = [{"type": "text", "text": "a"}, {"type": "image"}, {"type": "text", "text": "b"}, {"type": "image"}]
        self.assertEqual(tu.text_of(blocks), ("ab", 2))

    def test_summarize_input(self):
        self.assertEqual(tu.summarize_input("Bash", {"command": "ls   -la\n  /x"}), "ls -la /x")
        self.assertEqual(len(tu.summarize_input("Bash", {"command": "a" * 200})), 90)
        self.assertEqual(tu.summarize_input("Read", {"file_path": "/a/b"}), "file_path=/a/b")
        self.assertEqual(tu.summarize_input("Grep", {"pattern": "p", "path": "."}), "pattern=p")
        self.assertEqual(tu.summarize_input("Other", {"k": 1}), '{"k": 1}')

    def test_in_window(self):
        self.assertTrue(tu.in_window("2030-01-01", "", ""))
        self.assertTrue(tu.in_window("2030-01-02", "2030-01-02", "2030-01-02"))
        self.assertFalse(tu.in_window("2030-01-01", "2030-01-02", ""))
        self.assertFalse(tu.in_window("2030-01-03", "", "2030-01-02"))


class TestGolden(unittest.TestCase):
    def check(self, name, fixture, *extra):
        out = io.StringIO()
        argv = ["token_usage.py", os.path.join(FIXTURES, fixture)] + list(extra)
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            tu.main()
        path = os.path.join(GOLDEN, name + ".txt")
        if os.environ.get("UPDATE_GOLDEN") == "1":
            with open(path, "w", encoding="utf-8") as f:
                f.write(out.getvalue())
        with open(path, encoding="utf-8") as f:
            self.assertEqual(out.getvalue(), f.read())

    def test_basic(self):
        self.check("basic", "session_basic.jsonl")

    def test_basic_window(self):
        self.check("basic_window", "session_basic.jsonl", "--since", "2030-01-01T10:01:00Z", "--until", "2030-01-01T23:59:59Z", "--top", "2")

    def test_tests(self):
        self.check("tests", "session_tests.jsonl")


if __name__ == "__main__":
    unittest.main()
