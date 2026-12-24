"""End to end against local pages. Needs websockets and a Chrome, Chromium or Brave (skipped without one)."""
import base64
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent / "mobile-shot"
BROWSER = os.environ.get("MOBILE_SHOT_CHROME") or next(
    (b for b in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser") if shutil.which(b)), None)


def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/"


class Quiet(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, headers=()):
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(*args, env=None):
    env = {**os.environ, "MOBILE_SHOT_CONFIG": "/nonexistent", **(env or {})}
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, timeout=120, env=env)


@unittest.skipUnless(BROWSER, "no Chrome, Chromium or Brave")
class EndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = (HERE / "fixture.html").read_bytes()

        class Page(Quiet):
            def do_GET(self):
                self.send(200, page)

        cls.server, cls.url = serve(Page)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_touch_typing_probe_and_screenshots(self):
        with tempfile.TemporaryDirectory() as out:
            r = run(self.url, "--out", out, "--step", "tap:#name", "--step", "compose:two words",
                    "--step", "tap:#order", "--step", "js:document.getElementById('out').textContent",
                    "--step", "probe", "--step", "shot:screen")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("ordered by touch: two words", r.stdout)
            self.assertIn('"coarse": true', r.stdout)
            for found in ('input#name', '14px', 'button.dot \\"info\\" 24x24', 'Ten pixel legal text'):
                self.assertIn(found, r.stdout)
            self.assertTrue((Path(out) / "screen.png").read_bytes().startswith(b"\x89PNG"))

    def test_desktop_has_a_mouse(self):
        with tempfile.TemporaryDirectory() as out:
            r = run(self.url, "--out", out, "--desktop", "--w", "1200", "--step", "probe")
            self.assertIn('"coarse": false', r.stdout, r.stderr)

    def test_basic_auth_stays_on_the_target_origin(self):
        seen = {"other": [], "target": []}
        wanted = "Basic " + base64.b64encode(b"alice:s3cret").decode()

        class Other(Quiet):
            def do_GET(self):
                seen["other"].append(self.headers.get("Authorization"))
                self.send(401, b"no", [("WWW-Authenticate", 'Basic realm="other"')])

        other, other_url = serve(Other)

        class Target(Quiet):
            def do_GET(self):
                seen["target"].append(self.headers.get("Authorization"))
                if self.headers.get("Authorization") != wanted:
                    return self.send(401, b"no", [("WWW-Authenticate", 'Basic realm="t"')])
                self.send(200, f'<h1>inside</h1><img src="{other_url}pixel.png">'.encode())

        target, url = serve(Target)
        try:
            with tempfile.TemporaryDirectory() as out:
                r = run(url, "--out", out, "--auth", "alice:s3cret", "--step", "wait:1",
                        "--step", "js:document.querySelector('h1').textContent")
            self.assertIn("inside", r.stdout, r.stderr)
            self.assertIn(wanted, seen["target"])
            self.assertTrue(seen["other"], "the third party was never requested")
            self.assertEqual(set(seen["other"]), {None})
        finally:
            target.shutdown()
            target.server_close()
            other.shutdown()
            other.server_close()


class Setup(unittest.TestCase):
    def test_missing_browser_is_a_clear_error(self):
        r = run("http://127.0.0.1:1/", "--out", tempfile.mkdtemp(), env={"MOBILE_SHOT_CHROME": "no-such-browser"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("no Chrome", r.stderr)

    def test_unknown_config_key_is_refused(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml") as f:
            f.write("[defaults]\nwidth = 3\n")
            f.flush()
            r = run("x", "--out", "y", env={"MOBILE_SHOT_CONFIG": f.name})
        self.assertIn("unknown keys", r.stderr)


if __name__ == "__main__":
    unittest.main()
