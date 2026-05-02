import ast
import pathlib
import unittest


class BackendSyntaxTest(unittest.TestCase):
    def test_backend_python_files_parse(self):
        app_dir = pathlib.Path(__file__).resolve().parents[1] / "app"
        python_files = sorted(app_dir.rglob("*.py"))

        self.assertTrue(python_files, "Expected backend/app to contain Python files")

        for path in python_files:
            with self.subTest(path=str(path.relative_to(app_dir.parent))):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_production_service_python_files_parse(self):
        repo_dir = pathlib.Path(__file__).resolve().parents[2]
        app_dir = repo_dir / "production_service" / "app"
        python_files = sorted(app_dir.rglob("*.py"))

        self.assertTrue(python_files, "Expected production_service/app to contain Python files")

        for path in python_files:
            with self.subTest(path=str(path.relative_to(repo_dir))):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


if __name__ == "__main__":
    unittest.main()
