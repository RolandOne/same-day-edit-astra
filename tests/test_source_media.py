"""Run with python3 -B -m unittest discover -s tests. No external media or credentials."""

import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/astra-sde/scripts"
sys.path.insert(0, str(SCRIPTS))
import assemble
import source_media as src

URL = "https://youtu.be/abcdefghijk?feature=shared"
SHOT = {"url": URL, "rights": "Own footage", "in": 0.5, "out": 1.5, "max_height": 360}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class TestSource(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.input = self.root / "source.json"
        self.original = self.root / "demo.mp4"

    def prepare(self, shots, dest="prepared", fetch=False):
        self.input.write_text(json.dumps({"fps": 30, "size": [320, 180], "shots": shots}))
        directory = self.root / dest
        src.prepare(self.input, directory, fetch=fetch)
        return json.loads((directory / "sources.json").read_text())

    def make_clip(self):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "2",
                        "-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart",
                        self.original], check=True)

    def test_normalize(self):
        self.assertEqual(src.canonical(URL), src.canonical("https://www.youtube.com/shorts/abcdefghijk"))
        self.assertEqual(src.canonical("https://facebook.com/watch?v=123&t=10"),
                         "https://www.facebook.com/watch/?v=123")
        for page in ("instagram.com/reel/abC1/", "facebook.com/share/v/abC1/", "dailymotion.com/video/xy1"):
            self.assertNotIn("token", src.canonical("https://" + page + "?token=private"))
        for bad in ("http://example.org", "https://youtube.com.evil.test/watch?v=abcdefghijk",
                    "https://user@instagram.com/reel/abc/", "https://youtube.com/playlist?list=abc"):
            with self.assertRaises(ValueError):
                src.canonical(bad)

    def test_no_implicit_network(self):
        with patch.object(src, "ytdlp", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "No cached"):
                self.prepare([SHOT])
            for change in ({"rights": ""}, {"rights": "pending"}, {"in": -1}, {"out": 0.4}, {"max_height": 0}):
                with self.assertRaises(ValueError):
                    self.prepare([{**SHOT, **change}], fetch=True)
            self.assertFalse((self.root / "prepared").exists())

    def test_stop_before_media(self):
        for metadata in ({"categories": ["Music"]}, {"track": "Song"}, {"is_live": True},
                         {"_type": "playlist"}, {"has_drm": True}, {"availability": "needs_auth"}, {"duration": 1}):
            with patch.object(src, "ytdlp", return_value=json.dumps(metadata)) as tool:
                with self.assertRaises(ValueError):
                    self.prepare([SHOT], fetch=True)
                self.assertEqual(tool.call_count, 1)
                self.assertIn("--skip-download", tool.call_args.args)

    def test_failed_download_never_cached(self):
        self.make_clip()

        def wrong_clip(url, start, end, height, folder):
            return Path(shutil.copy(self.original, folder / "clip.mp4")), {}

        with patch.object(src, "download", side_effect=wrong_clip):
            for shot in (SHOT, {**SHOT, "in": 0, "out": 2, "max_height": 90}):
                with self.assertRaisesRegex(ValueError, "size or duration"):
                    self.prepare([shot], fetch=True)
                self.assertEqual(list((self.root / "media/astra-cache").iterdir()), [])

    def test_local_and_cache(self):
        self.make_clip()
        def fake_download(url, start, end, height, folder):
            return Path(shutil.copy(self.original, folder / "clip.mp4")), {"title": "Fixture"}

        shot = {**SHOT, "in": 0, "out": 2}
        with patch.object(src, "download", side_effect=fake_download) as download:
            records = self.prepare([{**SHOT, "file": "demo.mp4"}, shot,
                                    {**shot, "url": "https://youtube.com/watch?v=abcdefghijk"}], fetch=True)
            self.assertEqual(download.call_count, 1)
            self.assertEqual(records[0]["local"]["in"], .5)
            self.assertEqual(records[1]["local"], records[2]["local"])
            self.prepare([shot], "offline")
            (self.root / "prepared" / records[1]["local"]["file"]).write_bytes(b"damaged")
            with self.assertRaisesRegex(ValueError, "Cache mismatch"):
                self.prepare([shot], "broken")
            with self.assertRaisesRegex(ValueError, "exceeds"):
                self.prepare([{"file": "demo.mp4", "in": 0, "out": 6}], "long")

    @unittest.skipUnless(shutil.which("yt-dlp"), "optional yt-dlp not installed")
    def test_section_to_export(self):
        self.make_clip()
        # Serve our own test pattern on loopback. Only the transport URL is replaced.
        with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(self.root))) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            original = src.ytdlp
            def loopback(url, *args):
                return original(f"http://127.0.0.1:{server.server_port}/demo.mp4", *args)
            try:
                with patch.object(src, "ytdlp", side_effect=loopback):
                    result = self.prepare([SHOT, {"file": "demo.mp4", "in": .25, "out": .75}], fetch=True)
            finally:
                server.shutdown()
                thread.join()
        self.assertEqual(result[0]["local"]["in"], 0)
        self.assertTrue(result[0]["audio"])
        self.assertAlmostEqual(result[0]["duration"], 1, delta=.04)
        dest = self.root / "renders"
        assemble.assemble(self.root / "prepared/plan.json", dest)
        subprocess.run([sys.executable, "-B", SCRIPTS / "check_cut.py", dest / "rough.mp4", dest / "review",
                        "--cuts", dest / "cuts.json", "--audio", "required", "--fps", "30", "--frames", "45"],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main()
