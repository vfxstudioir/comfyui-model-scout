import tempfile
import unittest
from pathlib import Path

from comfyui_model_scout.core import scan_models


class ScanModelsTests(unittest.TestCase):
    def test_inventory_and_empty_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "checkpoints").mkdir()
            (root / "loras").mkdir()
            (root / "checkpoints" / "demo.safetensors").write_bytes(b"abc")
            report = scan_models(root)
            self.assertEqual(report["summary"]["files"], 1)
            self.assertEqual(report["summary"]["bytes"], 3)
            self.assertIn("loras", report["empty_directories"])
            self.assertEqual(report["files"][0]["extension"], ".safetensors")

    def test_duplicate_detection_uses_content(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.bin").write_bytes(b"same data")
            (root / "b.bin").write_bytes(b"same data")
            (root / "c.bin").write_bytes(b"different")
            report = scan_models(root, duplicates=True)
            self.assertEqual(report["summary"]["duplicate_groups"], 1)
            self.assertEqual(
                set(report["duplicate_groups"][0]["files"]),
                {"a.bin", "b.bin"}
            )

    def test_missing_path_raises(self):
        with tempfile.TemporaryDirectory() as temp:
            missing = Path(temp) / "missing"
            with self.assertRaises(FileNotFoundError):
                scan_models(missing)


if __name__ == "__main__":
    unittest.main()
