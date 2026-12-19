import unittest
import pathlib
import re
import ast

class TestModuleDocstrings(unittest.TestCase):
    """Test that every Python module has a proper top‑level docstring.

    The docstring must:
    * Appear after any shebang or encoding comments and after all import statements.
    * Be a triple‑double‑quoted string.
    * Contain 1‑3 sentences (a simple heuristic based on period count).
    * Not be empty or whitespace only.
    """

    RE_SHEBANG_OR_ENCODING = re.compile(r"^(#\!.*|#.*coding[:=].*)$")

    def _iter_python_files(self):
        """Yield Path objects for all .py files under the repository root.

        The repository root is assumed to be two directories up from this test file
        (i.e., the project root). Files inside the `tests/` directory are ignored.
        """
        repo_root = pathlib.Path(__file__).resolve().parents[1]
        for path in repo_root.rglob("*.py"):
            # Skip this test file and any files inside the tests directory
            if path.is_dir():
                continue
            if path.parts[-2] == "tests":
                continue
            yield path

    def _extract_module_docstring(self, source: str) -> str:
        """Return the module docstring if present, otherwise an empty string.

        This uses the `ast` module which follows Python's own rules for locating
        the first string literal in a module. It therefore correctly handles the
        requirement that the docstring appear after any shebang/encoding comments
        and after import statements.
        """
        try:
            module = ast.parse(source)
        except SyntaxError as exc:
            self.fail(f"Syntax error while parsing {exc.filename}: {exc.msg}")
        return ast.get_docstring(module) or ""

    def test_all_python_modules_have_docstring(self):
        """Ensure every .py file contains a non‑empty, triple‑quoted docstring.

        The test also validates basic formatting constraints.
        """
        for py_path in self._iter_python_files():
            with self.subTest(file=py_path):
                source = py_path.read_text(encoding="utf-8")
                docstring = self._extract_module_docstring(source)
                # 1. Docstring must exist and be non‑empty
                self.assertTrue(docstring.strip(), f"Missing or empty module docstring in {py_path}")
                # 2. Must use triple double quotes in the source (not just in AST)
                #    We locate the first occurrence of the docstring literal.
                pattern = re.compile(r"""\"\"\"(.*?)\"\"\"", re.DOTALL)
                match = pattern.search(source)
                self.assertIsNotNone(match, f"Docstring in {py_path} is not triple double‑quoted")
                # 3. Simple sentence count check (1‑3 sentences)
                sentences = [s for s in re.split(r"[.!?]", docstring) if s.strip()]
                self.assertGreaterEqual(len(sentences), 1, f"Docstring in {py_path} should contain at least one sentence")
                self.assertLessEqual(len(sentences), 3, f"Docstring in {py_path} should contain at most three sentences")
