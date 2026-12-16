"""Verify or fetch the shared video and music demos with a lazy curl fallback."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from contextlib import closing
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urljoin, urlsplit

REPO = "shines77/optical-illusion-video"


class Asset(NamedTuple):
    name: str
    size: int
    sha: str

    @property
    def raw(self):
        return {
            "github.com": f"https://github.com/{REPO}/raw/refs/heads/master/examples/{self.name}",
            "gitee.com": f"https://gitee.com/{REPO}/raw/master/examples/{self.name}",
        }


ASSETS = {
    "video": Asset(
        "GPT-6.3-Astra-running-dog.mp4", 10127514,
        "67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27",
    ),
    "dog-bgm": Asset(
        "vanishing-dog-square-v1.aac", 372529,
        "7bf7f3e4f011d74339591d0d437144c1579920fc34568a55260870f67d892b13",
    ),
    "gallop-bgm": Asset(
        "vanishing-gallop-square-v1.aac", 372598,
        "17d7f75b4d1d684f96968d63e4da72a5c6ec635c72b31e0bae38a8db769121a5",
    ),
}
GROUPS = {"bgm": ("dog-bgm", "gallop-bgm"), "all": tuple(ASSETS)}
# The original single-video interface stays available to existing callers.
NAME, SIZE, SHA = ASSETS["video"]
RAW = ASSETS["video"].raw
DOWNLOAD_TIMEOUT = 60
MAX_REDIRECTS = 5
DOWNLOAD_HOSTS = {*RAW, "raw.githubusercontent.com", "raw.giteeusercontent.com"}


def valid(path, asset=ASSETS["video"]):
    if not path.is_file() or path.stat().st_size != asset.size:
        return False
    return hashlib.sha256(path.read_bytes()).hexdigest() == asset.sha


def install_curl():
    """Use an available package manager only after all Python transfers failed."""
    if os.name == "nt":
        commands = [
            [
                "winget",
                "install",
                "--id",
                "cURL.cURL",
                "--exact",
                "--source",
                "winget",
                "--silent",
                "--disable-interactivity",
            ],
            ["choco", "install", "curl", "-y"],
        ]
    else:
        commands = [
            ["brew", "install", "curl"],
            ["apt-get", "install", "-y", "curl"],
            ["dnf", "install", "-y", "curl"],
            ["pacman", "-S", "--needed", "--noconfirm", "curl"],
            ["apk", "add", "curl"],
            ["zypper", "--non-interactive", "install", "curl"],
        ]
    for cmd in commands:
        if shutil.which(cmd[0]):
            subprocess.run(cmd, check=True, stdout=sys.stderr, timeout=300)
            return
    raise OSError("No supported package manager for curl")


def ensure_curl():
    name = "curl.exe" if os.name == "nt" else "curl"
    executable = shutil.which(name)
    if executable:
        return executable
    install_curl()
    # A new WinGet link or a keg-only Homebrew binary may not yet be on PATH.
    executable = shutil.which(name)
    if not executable and os.name == "nt" and "LOCALAPPDATA" in os.environ:
        executable = shutil.which(name, path=str(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/WinGet/Links"))
    if not executable and os.name != "nt" and shutil.which("brew"):
        prefix = subprocess.check_output(["brew", "--prefix", "curl"], text=True, timeout=30).strip()
        executable = shutil.which(name, path=str(Path(prefix) / "bin"))
    if not executable:
        raise OSError("curl unavailable after installation")
    return executable


def python_request(target, pending, size):
    path = target.path or "/"
    if target.query:
        path += "?" + target.query
    # Keep HTTP/1.1 defaults. Connection: close stalled near EOF on the GitHub raw route.
    with closing(HTTPSConnection(target.hostname, timeout=DOWNLOAD_TIMEOUT)) as conn:
        conn.request("GET", path)
        with conn.getresponse() as response:
            if response.status == 200:
                with pending.open("xb") as out:
                    while chunk := response.read(256 * 1024):
                        if out.tell() + len(chunk) > size:
                            raise ValueError("Response exceeds reference size")
                        out.write(chunk)
            return response.status, response.getheader("Location")


def curl_request(executable, target, pending, size):
    # Handle each hop here so curl and Python enforce the same redirect policy.
    cmd = [
        executable,
        "-q",
        "--silent",
        "--show-error",
        "--globoff",
        "--proto",
        "=https",
        "--connect-timeout",
        str(DOWNLOAD_TIMEOUT),
        "--max-time",
        str(DOWNLOAD_TIMEOUT),
        "--max-filesize",
        str(size),
        "--output",
        str(pending),
        "--write-out",
        "%{http_code}\\n%{redirect_url}",
        target.geturl(),
    ]
    try:
        proc = subprocess.run(
            cmd, check=False, capture_output=True, text=True, errors="replace", timeout=DOWNLOAD_TIMEOUT
        )
    except subprocess.TimeoutExpired as error:
        raise TimeoutError("curl transfer timed out") from error
    if proc.returncode:
        raise OSError(f"curl exit {proc.returncode}: {proc.stderr.strip()}")
    status, _, location = proc.stdout.partition("\n")
    return int(status), location.strip()


def download(url, pending, size, curl=None):
    """Validate each HTTPS redirect, including signed Gitee query strings."""
    for _ in range(MAX_REDIRECTS + 1):
        target = urlsplit(url)._replace(fragment="")
        if (
            target.scheme != "https"
            or target.hostname not in DOWNLOAD_HOSTS
            or target.username is not None
            or target.port not in (None, 443)
        ):
            raise ValueError("Unexpected reference download URL")
        if curl:
            status, location = curl_request(curl, target, pending, size)
        else:
            status, location = python_request(target, pending, size)
        if status == 200:
            return
        if status not in (301, 302, 303, 307, 308):
            raise HTTPException(f"HTTP {status} from {target.hostname}")
        if not location:
            raise ValueError("Redirect without Location")
        url = urljoin(url, location)
    raise ValueError("Too many reference redirects")


def fetch(host, path, asset, curl=None):
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        pending = Path(folder) / asset.name
        download(asset.raw[host], pending, asset.size, curl)
        if not valid(pending, asset):
            raise ValueError("Wrong size or SHA-256")
        # Publish the verified file atomically without replacing an existing file.
        if os.name == "nt":
            pending.rename(path)
        else:
            os.link(pending, path)


def ensure(workspace, language, key="video"):
    asset = ASSETS[key]
    path = workspace.resolve() / "examples" / asset.name
    lang = language.lower().replace("_", "-")
    hosts = list(asset.raw)
    if lang in ("zh-cn", "zh-sg") or lang.split("-")[:2] == ["zh", "hans"]:
        hosts.reverse()
    result = {"path": str(path), "errors": {}, "attempts": []}
    curl = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Three Python attempts in total, followed by one curl attempt per mirror.
        for index, host in enumerate([*hosts, hosts[0], *hosts]):
            if valid(path, asset):
                return dict(result, status="cached")
            if path.exists() or path.is_symlink():
                raise FileExistsError("Local file differs. Preserve it and resolve the conflict first.")
            if index == 3:
                try:
                    curl = ensure_curl()
                except (OSError, subprocess.SubprocessError) as error:
                    result["errors"]["curl"] = str(error)
                    break
            method = "curl" if curl else "python"
            attempt = {"method": method, "source": host}
            result["attempts"].append(attempt)
            try:
                fetch(host, path, asset, curl)
                return dict(result, status="downloaded", source=host, method=method)
            except (OSError, HTTPException, ValueError, subprocess.SubprocessError) as error:
                if isinstance(error, OSError) and error.filename is not None:
                    raise
                message = str(error) or type(error).__name__
                attempt["error"] = message
                result["errors"][host] = message
        if valid(path, asset):
            return dict(result, status="cached")
    except OSError as error:
        result["errors"]["local"] = str(error)
    return dict(
        result,
        status="manual",
        instruction=f"Open either examples directory, select {asset.name}, download it and save it to {path}",
        urls=[f"https://{h}/{REPO}/tree/master/examples" for h in hosts],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--language", default="en", help="Use zh-Hans for a Simplified Chinese request.")
    parser.add_argument("--asset", choices=(*ASSETS, *GROUPS), default="video",
                        help="One example or a group. Defaults to the original video.")
    args = parser.parse_args()
    keys = GROUPS.get(args.asset, (args.asset,))
    results = {key: ensure(args.workspace, args.language, key) for key in keys}
    print(json.dumps(results if args.asset in GROUPS else results[args.asset]))
    return int(any(info["status"] == "manual" for info in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
