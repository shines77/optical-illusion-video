"""Exercise both standalone installers offline with the repository's original clip."""

import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/optical-illusion-video/scripts"
spec = importlib.util.spec_from_file_location("installer", SCRIPTS / "ensure_reference.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


def reply(body=b"", status=200, location=None):
    headers = f"HTTP/1.1 {status} Test\r\nContent-Length: {len(body)}\r\n"
    if location is not None:
        headers += f"Location: {location}\r\n"
    return io.BytesIO(headers.encode("ascii") + b"\r\n" + body)


class ReferenceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.path = self.workspace / "examples" / ref.NAME
        self.data = (ROOT / "examples" / ref.NAME).read_bytes()
        self.replies = []
        self.requests = []

        # Replace only the socket. Exercise the real HTTP/1.1 request and response code offline.
        def connect(conn):
            self.assertEqual(conn.timeout, 25)
            stream = self.replies.pop(0)
            sock = Mock()
            sock.makefile.return_value = stream
            sock.sendall.side_effect = lambda wire: self.record(conn.host, wire)
            self.addCleanup(sock.close.assert_called_once)
            self.addCleanup(self.assert_stream_closed, stream)
            conn.sock = sock

        transport = patch.object(ref.HTTPSConnection, "connect", connect)
        transport.start()
        self.addCleanup(transport.stop)

    def assert_stream_closed(self, stream):
        self.assertTrue(stream.closed)

    def record(self, host, wire):
        method, path, protocol = wire.decode("ascii").splitlines()[0].split()
        self.assertEqual((method, protocol), ("GET", "HTTP/1.1"))
        self.assertNotIn(b"\r\nconnection:", wire.lower())
        self.requests.append(f"https://{host}{path}")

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
            with self.subTest(lang=lang):
                self.requests.clear()
                self.replies = [reply(status=503), reply(status=404)]
                result = ref.ensure(self.workspace, lang)
                order = -1 if lang == "zh-Hans" else 1
                self.assertEqual(self.requests, raw[::order])
                self.assertEqual(result["status"], "manual")
                self.assertEqual(result["urls"], pages[::order])
                self.assertIn(ref.NAME, result["instruction"])
                self.assertIn(str(self.path), result["instruction"])
        for name in ("optical-illusion-video", "optical-illusion-video-en"):
            policy = (ROOT / "skills" / name / "examples/running-dog.md").read_text(encoding="utf8")
            for url in raw + pages:
                self.assertIn(f"({url})", policy)

    def test_download_once(self):
        self.replies = [reply(self.data)]
        self.assertEqual(ref.ensure(self.workspace, "zh-Hans")["source"], "gitee.com")
        self.assertEqual(ref.ensure(self.workspace, "en")["status"], "cached")
        self.assertEqual(self.requests, [ref.RAW["gitee.com"]])
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_github_redirect(self):
        raw = f"https://raw.githubusercontent.com/{ref.REPO}/refs/heads/master/examples/{ref.NAME}"
        self.replies = [
            reply(status=302, location=raw),
            reply(status=307, location="/clip?version=2#fragment"),
            reply(self.data),
        ]
        result = ref.ensure(self.workspace, "en")
        self.assertEqual(result["source"], "github.com")
        self.assertEqual(result["errors"], {})
        self.assertEqual(
            self.requests, [ref.RAW["github.com"], raw, "https://raw.githubusercontent.com/clip?version=2"]
        )
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_gitee_redirect_preserves_query(self):
        raw = f"https://raw.giteeusercontent.com/{ref.NAME}?expires=123&signature=a%2Bb%3D"
        self.replies = [reply(status=302, location=raw), reply(self.data)]
        result = ref.ensure(self.workspace, "zh-Hans")
        self.assertEqual(result["source"], "gitee.com")
        self.assertEqual(result["errors"], {})
        self.assertEqual(self.requests, [ref.RAW["gitee.com"], raw])
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_invalid_redirects_fall_back(self):
        for location in (
            None,
            "http://github.com/file",
            "https://other.example/file",
            "https://github.com:8443/file",
        ):
            with self.subTest(location=location):
                self.requests.clear()
                self.replies = [reply(status=302, location=location), reply(self.data)]
                result = ref.ensure(self.workspace, "en")
                self.assertEqual(self.requests, list(ref.RAW.values()))
                self.assertEqual(result["source"], "gitee.com")
                self.path.unlink()

    def test_redirect_limit(self):
        self.replies = [reply(status=301, location="/loop") for _ in range(ref.MAX_REDIRECTS + 1)]
        self.replies.append(reply(self.data))
        result = ref.ensure(self.workspace, "en")
        self.assertIn("Too many", result["errors"]["github.com"])
        self.assertEqual(result["source"], "gitee.com")

    def test_fallback(self):
        for lang, host in [("zh-CN", "gitee.com"), ("zh-Hant", "github.com"), ("", "github.com")]:
            with self.subTest(lang=lang):
                self.requests.clear()
                self.replies = [reply(b"<html>"), reply(self.data)]
                result = ref.ensure(self.workspace, lang)
                self.assertEqual(self.requests[0], ref.RAW[host])
                self.assertNotEqual(host, result["source"])
                self.assertEqual(result["status"], "downloaded")
                self.path.unlink()

    def test_timeout_during_read(self):
        stream = reply(self.data)
        stream.read = Mock(side_effect=[self.data[:262144], TimeoutError("stalled")])
        self.replies = [stream, reply(self.data)]
        result = ref.ensure(self.workspace, "en")
        self.assertEqual(result["errors"], {"github.com": "stalled"})
        self.assertEqual(result["source"], "gitee.com")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_manual_and_conflict(self):
        self.replies = [reply(self.data + b"x"), reply(bytes(len(self.data)))]
        result = ref.ensure(self.workspace, "fr")
        self.assertEqual(result["status"], "manual")
        self.assertIn("exceeds", result["errors"]["github.com"])
        self.assertIn("SHA-256", result["errors"]["gitee.com"])
        self.assertEqual(Path(result["path"]), self.path)
        self.assertFalse(list(self.path.parent.iterdir()))
        self.path.write_bytes(b"mine")
        self.assertIn("local", ref.ensure(self.workspace, "en")["errors"])
        self.assertEqual(self.path.read_bytes(), b"mine")
        self.assertEqual(len(self.requests), 2)


if __name__ == "__main__":
    unittest.main()
