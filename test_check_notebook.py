"""Synthetic local fixtures only; never invoke a notebook kernel."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from check_notebook import inspect_notebook, inspect_export, file_digest, main


class NotebookCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.nb = self.root / "sample.ipynb"
        self.html = self.root / "sample.html"
        self.html.write_text("<html><body>historical sample</body></html>", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def fixture(self, source):
        self.nb.write_text(json.dumps({"nbformat": 4, "cells": [
            {"cell_type": "markdown", "source": ["# sample"]},
            {"cell_type": "code", "source": source, "outputs": [{"text": "not inspected"}]},
        ]}), encoding="utf-8")

    def test_list_and_string_sources_compile_without_execution(self):
        self.fixture(["raise RuntimeError('must not execute')", "\n"])
        self.assertEqual(inspect_notebook(self.nb), (2, 1))
        self.fixture("raise RuntimeError('must not execute')")
        self.assertEqual(inspect_notebook(self.nb), (2, 1))

    def test_syntax_error_does_not_echo_source(self):
        self.fixture("secret_placeholder = (")
        with self.assertRaisesRegex(ValueError, "cell 2") as caught:
            inspect_notebook(self.nb)
        self.assertNotIn("secret_placeholder", str(caught.exception))

    def test_wrong_source_types(self):
        for source in [None, [1], {"source": "x"}, "x = 1\x00"]:
            with self.subTest(source=source):
                self.fixture(source)
                with self.assertRaises(ValueError):
                    inspect_notebook(self.nb)

    def test_html_not_a_notebook(self):
        self.nb.write_text("<html>historical</html>", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "JSON"):
            inspect_notebook(self.nb)
        with self.assertRaisesRegex(ValueError, "ipynb"):
            inspect_notebook(self.html)

    def test_bad_structure(self):
        for value in [[], {"nbformat": 3, "cells": []}, {"nbformat": 4, "cells": {}},
                      {"nbformat": 4, "cells": [None]}, {"nbformat": 4, "cells": []},
                      {"nbformat": 4, "cells": [{"cell_type": []}]}, {"nbformat": 4.0, "cells": []}]:
            with self.subTest(value=value):
                self.nb.write_text(json.dumps(value), encoding="utf-8")
                with self.assertRaises(ValueError):
                    inspect_notebook(self.nb)

    def test_ambiguous_or_nonstandard_json_is_rejected(self):
        for payload in [
            '{"nbformat":3,"nbformat":4,"cells":[{"cell_type":"code","source":"x=1"}]}',
            '{"nbformat":4,"cells":[{"cell_type":"code","source":"broken (","source":"x=1"}]}',
            '{"nbformat":4,"cells":[{"cell_type":"code","source":"x=1","metadata":{"x":NaN}}]}',
        ]:
            with self.subTest(payload=payload):
                self.nb.write_text(payload, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "JSON"):
                    inspect_notebook(self.nb)

    def test_deep_json_reports_clean_cli_failure(self):
        depth = 1500
        payload = '{"nbformat":4,"cells":' + '[' * depth + '0' + ']' * depth + '}'
        self.nb.write_text(payload, encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(main(["--notebook", str(self.nb), "--export", str(self.html)]), 1)
        self.assertIn("Offline check failed", errors.getvalue())
        self.assertIn("depth limits", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())

    def test_brackets_in_quoted_source_are_not_structural_nesting(self):
        self.fixture("x = " + repr('[' * 500 + '"' + '\\' + '}' * 500))
        self.assertEqual(inspect_notebook(self.nb), (2, 1))

    def test_export_header(self):
        inspect_export(self.html)
        self.html.write_text("not HTML", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "HTML"):
            inspect_export(self.html)

    def test_file_comparison(self):
        one, two = self.root / "one.pbix", self.root / "two.zip"
        one.write_bytes(b"synthetic fake dashboard")
        two.write_bytes(one.read_bytes())
        self.assertEqual(file_digest(one), file_digest(two))
        two.write_bytes(b"synthetic second dashboard")
        self.assertNotEqual(file_digest(one), file_digest(two))

    def test_cli_pass_and_mismatch(self):
        self.fixture("x = 1")
        one, two = self.root / "one.pbix", self.root / "two.zip"
        one.write_bytes(b"one")
        two.write_bytes(b"one")
        args = ["--notebook", str(self.nb), "--export", str(self.html),
                "--compare-dashboard", str(one), str(two)]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(args), 0)
        self.assertIn("No notebook execution", out.getvalue())
        two.write_bytes(b"two")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(args), 1)


if __name__ == "__main__":
    unittest.main()
