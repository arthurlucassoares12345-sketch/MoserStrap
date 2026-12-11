import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from moserstrap import FlagEngine, PRESETS, find_settings_file, validate_flags


class FlagEngineTests(unittest.TestCase):
    def test_saves_and_reloads_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ClientAppSettings.json"
            engine = FlagEngine(target)
            engine.set_flag("FFlagExample", True)

            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"FFlagExample": True})
            self.assertEqual(FlagEngine(target).flags, {"FFlagExample": True})

    def test_preset_replaces_flags_and_reset_empties_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ClientAppSettings.json"
            engine = FlagEngine(target)
            engine.set_flag("CustomFlag", "value")
            engine.apply_preset("FPS e contador")
            self.assertNotIn("CustomFlag", engine.flags)
            self.assertEqual(engine.flags, PRESETS["FPS e contador"])

            engine.apply_preset("Limpar configurações")
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {})

    def test_rejects_non_object_and_nested_values(self):
        with self.assertRaises(ValueError):
            validate_flags(["not", "an", "object"])
        with self.assertRaises(ValueError):
            validate_flags({"flag": {"nested": "value"}})

    def test_path_detection_returns_none_when_versions_directory_is_missing(self):
        with tempfile.TemporaryDirectory() as directory, patch("moserstrap.platform.system", return_value="Windows"), \
                patch.dict("moserstrap.os.environ", {"LOCALAPPDATA": directory}):
            self.assertIsNone(find_settings_file())


if __name__ == "__main__":
    unittest.main()
