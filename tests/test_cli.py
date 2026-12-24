"""The common verbs, in a throwaway HOME."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "mobile-shot"


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("XDG_", "MOBILE_SHOT_"))}
        self.env["HOME"] = str(self.home)

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args, **env):
        return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True,
                              env={**self.env, **env})

    def test_install_keeps_the_owners_file(self):
        self.assertEqual(self.run_tool("install").returncode, 0)
        path = Path(self.run_tool("config", "--path").stdout.strip())
        path.write_text("[defaults]\nw = 360\n")
        self.run_tool("install")
        self.assertEqual(json.loads(self.run_tool("config").stdout)["w"], 360)
        self.assertEqual(self.run_tool("uninstall").returncode, 0)
        self.assertTrue(path.exists())

    def test_home_variable_and_bad_file(self):
        (self.home / "config.toml").write_text("[defaults]\nnope = 1\n")
        self.assertEqual(self.run_tool("config", MOBILE_SHOT_HOME=str(self.home)).returncode, 2)

    def test_json_outputs(self):
        self.assertIn("name", json.loads(self.run_tool("doctor", "--json").stdout)[0])
        self.assertEqual(json.loads(self.run_tool("status", "--json").stdout)["units"], [])


if __name__ == "__main__":
    unittest.main()
