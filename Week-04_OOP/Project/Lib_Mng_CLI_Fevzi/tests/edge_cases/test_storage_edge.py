import json
import tempfile
import unittest
from pathlib import Path
from storage import JSONStorage


class TestStorageEdgeCases(unittest.TestCase):
    def test_missing_file_returns_empty_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lib = JSONStorage(Path(tmp) / "missing.json").load(default_name="Fallback")
            self.assertEqual(lib.name, "Fallback")
            self.assertEqual(lib.books, [])

    def test_corrupt_json_raises_json_decode_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupt.json"
            path.write_text("{invalid json", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                JSONStorage(path).load()

    def test_non_dict_json_root_returns_default_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "list_root.json"
            path.write_text("[]", encoding="utf-8")
            lib = JSONStorage(path).load(default_name="Recovered")
            self.assertEqual(lib.name, "Recovered")
            self.assertEqual(lib.books, [])


if __name__ == "__main__":
    unittest.main()
