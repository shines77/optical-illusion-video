"""Check optional audio detection and the install/recheck path without installing."""
import importlib.util
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def editions():
    for name in ("optical-illusion-video", "optical-illusion-video-en"):
        path = ROOT / "skills" / name / "scripts/preflight.py"
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module


class PreflightTest(unittest.TestCase):
    def test_exact_encoders(self):
        for app in editions():
            with self.subTest(app=app.__name__), patch.object(app, "working", return_value=True), \
                    patch.object(app.subprocess, "check_output") as query:
                query.return_value = " V..... libx264 H.264\n A..... aac_mf AAC\n"
                self.assertEqual(app.binaries(), [])
                self.assertEqual(app.binaries(True), ["aac"])
                query.return_value += " A....D aac AAC\n"
                self.assertEqual(app.binaries(True), [])
                query.return_value = " A....D aac AAC\n"
                self.assertEqual(app.binaries(True), ["libx264"])

    def test_read_only_and_recheck(self):
        for app in editions():
            with self.subTest(app=app.__name__), patch.object(app, "binaries") as binaries, \
                    patch.object(app, "ensure_python", return_value=(sys.executable, [])), \
                    patch.object(app, "install_ffmpeg") as install:
                binaries.side_effect = [["aac"], ["aac"], []]
                with patch.object(sys, "argv", ["preflight", "--with-audio", "--check-only"]), \
                        redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit) as error:
                    app.main()
                self.assertEqual(error.exception.code, 1)
                self.assertEqual(json.loads(out.getvalue())["missing"], ["aac"])
                install.assert_not_called()
                with patch.object(sys, "argv", ["preflight", "--with-audio"]), \
                        redirect_stdout(io.StringIO()) as out:
                    app.main()
                install.assert_called_once_with()
                self.assertEqual(json.loads(out.getvalue())["missing"], [])
                self.assertEqual([c.args for c in binaries.call_args_list], [(True,)] * 3)


if __name__ == "__main__":
    unittest.main()
