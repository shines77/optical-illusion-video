"""Exercise both standalone installers offline with the original clip and music demos."""

import importlib.util
import io
import json
import subprocess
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
        # Keep the original input, but expect the resolved destination even
        # when Windows supplies an 8.3 alias such as RUNNER~1 in TEMP.
        self.path = self.workspace.resolve() / "examples" / ref.NAME
        self.data = (ROOT / "examples" / ref.NAME).read_bytes()
        self.replies = []
        self.requests = []
        # An offline test must never launch an installer or network client.
        runner = patch.object(ref.subprocess, "run", side_effect=AssertionError("Unexpected subprocess"))
        self.run_command = runner.start()
        self.addCleanup(runner.stop)

        # Replace only the socket. Exercise the real HTTP/1.1 request and response code offline.
        def connect(conn):
            self.assertEqual(conn.timeout, 60)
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

    def test_example_catalog_matches_checkout_and_policies(self):
        for asset in ref.ASSETS.values():
            self.assertTrue(ref.valid(ROOT / "examples" / asset.name, asset))
            for package in ("optical-illusion-video", "optical-illusion-video-en"):
                base = ROOT / "skills" / package / "examples"
                policy = (base / "running-dog.md").read_text(encoding="utf8")
                self.assertFalse((base / asset.name).exists())
                for value in (asset.name, str(asset.size), asset.sha, *asset.raw.values()):
                    self.assertIn(value, policy)

    def test_music_download_mirrors_cache_and_size_limit(self):
        for key, lang, first in (("dog-bgm", "zh-Hans", "gitee.com"), ("gallop-bgm", "en", "github.com")):
            with self.subTest(key=key):
                asset = ref.ASSETS[key]
                data = (ROOT / "examples" / asset.name).read_bytes()
                self.requests.clear()
                self.replies = [reply(data + b"x"), reply(data)]
                result = ref.ensure(self.workspace, lang, key)
                self.assertIn("exceeds", result["errors"][first])
                self.assertEqual(result["status"], "downloaded")
                self.assertEqual(self.requests, [asset.raw[first], asset.raw[result["source"]]])
                self.assertNotEqual(first, result["source"])
                self.assertEqual(Path(result["path"]).read_bytes(), data)
                self.assertEqual(ref.ensure(self.workspace, lang, key)["status"], "cached")
        self.assertFalse(self.path.exists())

    def test_music_curl_uses_audio_limit(self):
        asset = ref.ASSETS["gallop-bgm"]
        data = (ROOT / "examples" / asset.name).read_bytes()
        self.replies = [reply(bytes(len(data))) for _ in range(3)]

        def transfer(cmd, **kwargs):
            self.assertEqual(cmd[cmd.index("--max-filesize") + 1], str(len(data)))
            self.assertEqual(cmd[-1], asset.raw["gitee.com"])
            Path(cmd[cmd.index("--output") + 1]).write_bytes(data)
            return subprocess.CompletedProcess(cmd, 0, "200\n")

        self.run_command.side_effect = transfer
        with patch.object(ref, "ensure_curl", return_value="test-curl"):
            result = ref.ensure(self.workspace, "zh-Hans", "gallop-bgm")
        self.assertEqual(result["method"], "curl")
        self.assertEqual(len(result["attempts"]), 4)
        self.assertIn("SHA-256", result["attempts"][0]["error"])

    def test_group_preserves_conflict_and_continues(self):
        self.path.parent.mkdir()
        self.path.write_bytes(self.data)
        conflict = self.path.parent / ref.ASSETS["dog-bgm"].name
        conflict.write_bytes(b"local copy")
        other = ref.ASSETS["gallop-bgm"]
        self.replies = [reply((ROOT / "examples" / other.name).read_bytes())]
        args = ["ensure_reference.py", "--workspace", str(self.workspace), "--asset", "all"]
        with patch("sys.argv", args), patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(ref.main(), 1)
        results = json.loads(out.getvalue())
        self.assertEqual(results["video"]["status"], "cached")
        self.assertEqual(results["dog-bgm"]["status"], "manual")
        self.assertIn(str(conflict), results["dog-bgm"]["instruction"])
        self.assertEqual(conflict.read_bytes(), b"local copy")
        self.assertEqual(results["gallop-bgm"]["status"], "downloaded")
        self.assertEqual(self.requests, [other.raw["github.com"]])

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
                self.replies = [reply(status=503), reply(status=404), reply(status=503)]
                with patch.object(ref, "ensure_curl", side_effect=OSError("curl unavailable")):
                    result = ref.ensure(self.workspace, lang)
                order = -1 if lang == "zh-Hans" else 1
                self.assertEqual(self.requests, raw[::order] + raw[::order][:1])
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

    def test_python_third_attempt_and_cache_never_probe_curl(self):
        self.replies = [reply(status=503), reply(status=503), reply(self.data)]
        with patch.object(ref, "ensure_curl") as curl:
            result = ref.ensure(self.workspace, "zh-Hans")
            self.assertEqual(result["method"], "python")
            self.assertEqual(
                [a["source"] for a in result["attempts"]], ["gitee.com", "github.com", "gitee.com"]
            )
            self.assertEqual(ref.ensure(self.workspace, "en")["status"], "cached")
            curl.assert_not_called()

    def test_curl_both_priorities_and_hash_fallback(self):
        for lang, hosts in [("en", list(ref.RAW)), ("zh-Hans", list(reversed(ref.RAW)))]:
            with self.subTest(lang=lang):
                self.requests.clear()
                self.replies = [reply(status=503) for _ in range(3)]
                urls = []
                signed = "https://raw.giteeusercontent.com/clip?a=b%2B1&expires=2"

                def run(cmd, *, urls=urls, hosts=hosts, signed=signed, **kwargs):
                    self.assertFalse(kwargs.get("shell"))
                    self.assertEqual(cmd[:2], ["test-curl", "-q"])
                    self.assertNotIn("--location", cmd)
                    self.assertEqual(cmd[cmd.index("--connect-timeout") + 1], "60")
                    self.assertEqual(cmd[cmd.index("--max-time") + 1], "60")
                    self.assertEqual(kwargs["timeout"], 60)
                    self.assertEqual(cmd[cmd.index("--max-filesize") + 1], str(ref.SIZE))
                    urls.append(cmd[-1])
                    target = Path(cmd[cmd.index("--output") + 1])
                    if len(urls) == 1:
                        target.write_bytes(bytes(len(self.data)))
                    elif len(urls) == 2 and hosts[1] == "gitee.com":
                        target.write_bytes(b"redirect")
                        return subprocess.CompletedProcess(cmd, 0, "302\n" + signed)
                    else:
                        target.write_bytes(self.data)
                    return subprocess.CompletedProcess(cmd, 0, "200\n")

                self.run_command.side_effect = run
                with (
                    patch.object(ref.shutil, "which", return_value="test-curl"),
                    patch.object(ref, "install_curl") as install,
                ):
                    result = ref.ensure(self.workspace, lang)
                    install.assert_not_called()
                self.assertEqual(
                    urls, [ref.RAW[h] for h in hosts] + ([signed] if hosts[1] == "gitee.com" else [])
                )
                self.assertEqual([a["method"] for a in result["attempts"]], ["python"] * 3 + ["curl"] * 2)
                self.assertEqual([a["source"] for a in result["attempts"]], hosts + [hosts[0]] + hosts)
                self.assertEqual(result["source"], hosts[1])
                self.assertEqual(result["method"], "curl")
                self.assertIn("SHA-256", result["attempts"][3]["error"])
                self.assertEqual(self.path.read_bytes(), self.data)
                self.path.unlink()

    def test_missing_curl_install_and_recheck(self):
        self.replies = [reply(status=503) for _ in range(3)]
        self.run_command.side_effect = None
        with (
            patch.object(ref.shutil, "which", side_effect=[None, "manager", "new-curl"]),
            patch.object(ref, "curl_request") as transfer,
        ):

            def success(exe, target, pending, size):
                self.assertEqual(size, len(self.data))
                self.assertEqual(exe, "new-curl")
                self.assertEqual(target.hostname, "github.com")
                pending.write_bytes(self.data)
                return 200, None

            transfer.side_effect = success
            result = ref.ensure(self.workspace, "en")
        self.run_command.assert_called_once()
        self.assertIn("install", self.run_command.call_args.args[0])
        self.assertTrue(self.run_command.call_args.kwargs["check"])
        self.assertEqual(result["method"], "curl")
        self.assertEqual(len(result["attempts"]), 4)

    def test_curl_redirect_rejected_and_transfer_failure(self):
        self.replies = [reply(status=503) for _ in range(3)]
        self.run_command.side_effect = [
            subprocess.CompletedProcess([], 0, "302\nhttp://other.example/test"),
            subprocess.CompletedProcess([], 28, "", "Transfer timed out"),
        ]
        with patch.object(ref, "ensure_curl", return_value="test-curl"):
            result = ref.ensure(self.workspace, "en")
        self.assertEqual(result["status"], "manual")
        self.assertEqual(self.run_command.call_count, 2)
        self.assertIn("Unexpected", result["errors"]["github.com"])
        self.assertIn("curl exit 28", result["errors"]["gitee.com"])
        self.assertFalse(list(self.path.parent.iterdir()))

    def test_manual_path_uses_resolved_workspace(self):
        # Exercise an alias on hosts where Windows short names are unavailable.
        self.path.parent.mkdir()
        self.path.write_bytes(b"local copy")
        alias = self.workspace / "examples" / ".."
        result = ref.ensure(alias, "en")
        self.assertEqual(result["status"], "manual")
        self.assertEqual(result["path"], str(self.path))
        self.assertIn(str(self.path), result["instruction"])
        self.assertEqual(self.path.read_bytes(), b"local copy")

    def test_manual_and_conflict(self):
        self.replies = [reply(self.data + b"x"), reply(bytes(len(self.data))), reply(status=500)]
        with (
            patch.object(ref, "install_curl", side_effect=PermissionError("install denied")),
            patch.object(ref.shutil, "which", return_value=None),
        ):
            result = ref.ensure(self.workspace, "fr")
        self.assertEqual(result["status"], "manual")
        self.assertIn("exceeds", result["attempts"][0]["error"])
        self.assertIn("SHA-256", result["errors"]["gitee.com"])
        self.assertEqual(result["errors"]["curl"], "install denied")
        self.assertEqual(Path(result["path"]), self.path)
        self.assertFalse(list(self.path.parent.iterdir()))
        self.path.write_bytes(b"mine")
        with patch.object(ref, "ensure_curl") as curl:
            self.assertIn("local", ref.ensure(self.workspace, "en")["errors"])
            curl.assert_not_called()
        self.assertEqual(self.path.read_bytes(), b"mine")
        self.assertEqual(len(self.requests), 3)


if __name__ == "__main__":
    unittest.main()
