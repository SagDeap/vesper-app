"""Папка данных для собранной программы: Windows, macOS и Linux."""

import unittest
from pathlib import Path

from vesper.paths import _fallback_dir


class FallbackDirTest(unittest.TestCase):
    def test_windows(self):
        home = Path("/Users/vesper")
        self.assertEqual(_fallback_dir("win32", {"APPDATA": r"C:\Users\vesper\AppData\Roaming"}, home),
                         Path(r"C:\Users\vesper\AppData\Roaming") / "Vesper")
        self.assertEqual(_fallback_dir("win32", {}, home), home / "Vesper")

    def test_macos(self):
        home = Path("/Users/vesper")
        self.assertEqual(_fallback_dir("darwin", {}, home),
                         home / "Library" / "Application Support" / "Vesper")

    def test_linux(self):
        home = Path("/home/vesper")
        self.assertEqual(_fallback_dir("linux", {"XDG_DATA_HOME": "/tmp/data"}, home),
                         Path("/tmp/data") / "vesper")
        self.assertEqual(_fallback_dir("linux", {}, home), home / ".local" / "share" / "vesper")


if __name__ == "__main__":
    unittest.main()
