import unittest
import ast
from pathlib import Path

class TestModuleDocstrings(unittest.TestCase):
    def test_all_python_files_have_docstrings(self):
        root = Path(__file__).resolve().parent.parent
        py_files = list(root.glob('**/*.py'))
        # Exclude hidden or virtual env directories if any
        py_files = [f for f in py_files if '.git' not in f.parts and '__pycache__' not in f.parts]
        
        missing_docstrings = []
        for file_path in py_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            try:
                tree = ast.parse(content)
            except SyntaxError:
                continue
            
            docstring = ast.get_docstring(tree)
            if not docstring or len(docstring.strip()) == 0:
                missing_docstrings.append(str(file_path.relative_to(root)))
                
        self.assertEqual(
            missing_docstrings,
            [],
            f"The following Python files are missing module-level docstrings: {missing_docstrings}"
        )

if __name__ == '__main__':
    unittest.main()
