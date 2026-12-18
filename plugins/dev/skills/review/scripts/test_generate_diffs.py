"""Tests for generate_diffs.py's diff sets against a real repository."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generate_diffs

SCOPES = [f"scope:{n}" for n in range(20)]


class RenameTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.out = Path(tmp.name) / "diffs"
        self.repo.mkdir()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.write("old/manifest.json", SCOPES)
        self.commit()
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()

    def write(self, name, lines):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "change")

    def rename_diff(self, lines):
        """The diff set's only patch after moving the manifest and giving it `lines`."""
        (self.repo / "old/manifest.json").unlink()
        self.write("new/manifest.json", lines)
        self.commit()
        files = generate_diffs.generate_diff_set(self.out, self.base, "HEAD", [], "")
        self.assertEqual(files, 1)
        path, name = (self.out / "manifest.txt").read_text().rstrip("\n").split("\t")
        self.assertEqual(path, "new/manifest.json")
        return (self.out / name).read_text().splitlines()

    def changed_lines(self, patch):
        return [line for line in patch if line[0] in "+-" and not line.startswith(("+++", "---"))]

    def test_a_renamed_and_edited_file_shows_only_what_changed_in_it(self):
        patch = self.rename_diff(SCOPES + ["scope:admin"])
        self.assertIn("rename from old/manifest.json", patch)
        self.assertIn("rename to new/manifest.json", patch)
        self.assertEqual(self.changed_lines(patch), ["+scope:admin"])

    def test_a_pure_rename_shows_no_changed_content(self):
        patch = self.rename_diff(SCOPES)
        self.assertIn("similarity index 100%", patch)
        self.assertIn("rename from old/manifest.json", patch)
        self.assertEqual(self.changed_lines(patch), [])


if __name__ == "__main__":
    unittest.main()
