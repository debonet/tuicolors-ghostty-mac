import importlib.machinery
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bin"))
loader = importlib.machinery.SourceFileLoader("tuicolors_cli", str(ROOT / "bin" / "tuicolors"))
spec = importlib.util.spec_from_loader(loader.name, loader)
tuicolors = importlib.util.module_from_spec(spec)
loader.exec_module(tuicolors)


class FakePlatform:
    name = "test"

    def __init__(self, records=()):
        self.records = list(records)
        self.writes = []

    def get_terminal_records(self):
        return self.records

    def nearest_tty(self):
        return "/dev/test"

    def write_color(self, terminal, color):
        self.writes.append((terminal, color))


class TuicolorsSettingsTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "tmp")
        self.previous_xdg = os.environ.get("XDG_CONFIG_HOME")
        os.environ["XDG_CONFIG_HOME"] = str(pathlib.Path(self.temp.name) / "config-home")
        self.directory = pathlib.Path(self.temp.name) / "project"
        self.directory.mkdir()
        (self.directory / ".git").mkdir()

    def tearDown(self):
        if self.previous_xdg is None:
            os.environ.pop("XDG_CONFIG_HOME", None)
        else:
            os.environ["XDG_CONFIG_HOME"] = self.previous_xdg
        self.temp.cleanup()

    def test_default_is_portable_directory_setting_and_gitignored(self):
        settings = tuicolors.load_settings()
        self.assertEqual(settings["filename"], ".tuicolor")
        self.assertTrue(settings["perDirectory"])
        self.assertTrue(settings["addToGitignore"])

        tuicolors.save_override(str(self.directory), "#102030", settings)
        setting_file = self.directory / ".tuicolor"
        self.assertEqual(setting_file.read_text(), "#102030\n")
        self.assertEqual((self.directory / ".gitignore").read_text(), ".tuicolor\n")

        moved = self.directory.with_name("renamed-project")
        self.directory.rename(moved)
        self.assertEqual(tuicolors.load_override(str(moved), settings), "#102030")

    def test_clear_deletes_directory_setting_and_restores_title_color(self):
        settings = tuicolors.load_settings()
        tuicolors.save_override(str(self.directory), "#102030", settings)
        record = {
            "tty": "/dev/test",
            "directory": str(self.directory),
            "title": "Project Window",
        }
        platform = FakePlatform([record])

        tuicolors.reset_directory(str(self.directory), platform, settings)

        self.assertFalse((self.directory / ".tuicolor").exists())
        self.assertEqual(platform.writes, [(record, tuicolors.title_color("Project Window"))])

    def test_global_mode_keeps_path_keyed_setting_out_of_directory(self):
        settings = {
            "perDirectory": False,
            "filename": ".tuicolor",
            "addToGitignore": False,
        }
        tuicolors.save_override(str(self.directory), "#102030", settings)
        self.assertFalse((self.directory / ".tuicolor").exists())
        self.assertEqual(tuicolors.load_override(str(self.directory), settings), "#102030")

    def test_user_config_selects_filename_and_gitignore_behavior(self):
        config = pathlib.Path(tuicolors.settings_file())
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "perDirectory": True,
                    "filename": ".background-color",
                    "addToGitignore": False,
                }
            )
        )
        settings = tuicolors.load_settings()

        tuicolors.save_override(str(self.directory), "#102030", settings)

        self.assertEqual((self.directory / ".background-color").read_text(), "#102030\n")
        self.assertFalse((self.directory / ".gitignore").exists())

    def test_old_global_setting_migrates_into_directory_file(self):
        settings = tuicolors.load_settings()
        legacy_file = tuicolors.config_directory() / "directory-colors.json"
        legacy_file.parent.mkdir(parents=True)
        legacy_file.write_text(
            json.dumps({"version": 1, "directories": {str(self.directory): "#102030"}})
        )

        self.assertEqual(tuicolors.load_override(str(self.directory), settings), "#102030")
        self.assertEqual((self.directory / ".tuicolor").read_text(), "#102030\n")
        remaining = json.loads(legacy_file.read_text())["directories"]
        self.assertNotIn(str(self.directory), remaining)


if __name__ == "__main__":
    unittest.main()
