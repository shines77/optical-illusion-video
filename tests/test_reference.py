"""Exercise both standalone installers offline with the repository's original clip."""

import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/optical-illusion-video/scripts"
spec = importlib.util.spec_from_file_location("installer", SCRIPTS / "ensure_reference.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


class ReferenceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.path = self.workspace / "examples" / ref.NAME
        self.data = (ROOT / "examples" / ref.NAME).read_bytes()

    def test_identical_packages(self):
        other = ROOT / "skills/optical-illusion-video-en/scripts"
        self.assertEqual((other / "ensure_reference.py").read_bytes(), Path(ref.__file__).read_bytes())

    def test_raw_requests_and_manual_directories(self):
        base = "shines77/optical-illusion-video"
        clip = "examples/GPT-6.3-Astra-running-dog.mp4"
        raw = [
            f"https://github.com/{base}/raw/refs/heads/master/{clip}",
            f"https://gitee.com/{base}/raw/master/{clip}",
        ]
        pages = [f"https://{host}/{base}/tree/master/examples" for host in ("github.com", "gitee.com")]
        for lang in ("zh-Hans", "zh-Hant", "en", ""):
            with self.subTest(lang=lang), patch.object(ref, "urlopen", side_effect=TimeoutError()) as request:
                result = ref.ensure(self.workspace, lang)
                order = -1 if lang == "zh-Hans" else 1
                self.assertEqual([call.args[0] for call in request.call_args_list], raw[::order])
                self.assertEqual(result["status"], "manual")
                self.assertEqual(result["urls"], pages[::order])
                self.assertIn(ref.NAME, result["instruction"])
                self.assertIn(str(self.path), result["instruction"])
        for name in ("optical-illusion-video", "optical-illusion-video-en"):
            policy = (ROOT / "skills" / name / "examples/running-dog.md").read_text(encoding="utf8")
            for url in raw + pages:
                self.assertIn(f"({url})", policy)

    def test_download_once(self):
        with patch.object(ref, "urlopen", return_value=io.BytesIO(self.data)) as request:
            self.assertEqual(ref.ensure(self.workspace, "zh-Hans")["source"], "gitee.com")
            self.assertEqual(ref.ensure(self.workspace, "en")["status"], "cached")
            request.assert_called_once()
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_fallback(self):
        for lang, host in [("zh-CN", "gitee.com"), ("zh-Hant", "github.com"), ("", "github.com")]:
            with patch.object(
                ref, "urlopen", side_effect=[io.BytesIO(b"<html>"), io.BytesIO(self.data)]
            ) as request:
                result = ref.ensure(self.workspace, lang)
                self.assertEqual(request.call_args_list[0].args[0], ref.RAW[host])
                self.assertNotEqual(host, result["source"])
                self.assertEqual(result["status"], "downloaded")
                self.path.unlink()

    def test_manual_and_conflict(self):
        with patch.object(
            ref, "urlopen", side_effect=[TimeoutError(), io.BytesIO(bytes(len(self.data)))]
        ) as request:
            result = ref.ensure(self.workspace, "fr")
            self.assertEqual(result["status"], "manual")
            self.assertEqual(len(result["urls"]), 2)
            self.assertEqual(Path(result["path"]), self.path)
            self.assertFalse(list(self.path.parent.iterdir()))
            self.path.write_bytes(b"mine")
            self.assertIn("local", ref.ensure(self.workspace, "en")["errors"])
            self.assertEqual(self.path.read_bytes(), b"mine")
            self.assertEqual(request.call_count, 2)


if __name__ == "__main__":
    unittest.main()
