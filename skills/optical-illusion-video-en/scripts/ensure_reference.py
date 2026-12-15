"""Fetch the running-dog reference once per workspace using Python's standard library."""

import argparse
import hashlib
import json
import os
import tempfile
from contextlib import closing
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urljoin, urlsplit

NAME = "GPT-6.3-Astra-running-dog.mp4"
SIZE = 10127514
SHA = "67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27"
REPO = "shines77/optical-illusion-video"
RAW = {
    "github.com": f"https://github.com/{REPO}/raw/refs/heads/master/examples/{NAME}",
    "gitee.com": f"https://gitee.com/{REPO}/raw/master/examples/{NAME}",
}
MAX_REDIRECTS = 5
DOWNLOAD_HOSTS = {*RAW, "raw.githubusercontent.com", "raw.giteeusercontent.com"}


def valid(path):
    if not path.is_file() or path.stat().st_size != SIZE:
        return False
    return hashlib.sha256(path.read_bytes()).hexdigest() == SHA


def download(url, pending):
    """Follow HTTPS redirects and stream the original without requesting early connection closure."""
    for _ in range(MAX_REDIRECTS + 1):
        target = urlsplit(url)
        if (
            target.scheme != "https"
            or target.hostname not in DOWNLOAD_HOSTS
            or target.username is not None
            or target.port not in (None, 443)
        ):
            raise ValueError("Unexpected reference download URL")
        path = target.path or "/"
        if target.query:
            path += "?" + target.query
        # Keep HTTP/1.1 defaults. Connection: close stalled near EOF on the GitHub raw route.
        with closing(HTTPSConnection(target.hostname, timeout=25)) as conn:
            conn.request("GET", path)
            with conn.getresponse() as response:
                if response.status in (301, 302, 303, 307, 308):
                    location = response.getheader("Location")
                    if not location:
                        raise ValueError("Redirect without Location")
                    url = urljoin(url, location)
                    continue
                if response.status != 200:
                    raise HTTPException(f"HTTP {response.status} from {target.hostname}")
                with pending.open("xb") as out:
                    while chunk := response.read(256 * 1024):
                        if out.tell() + len(chunk) > SIZE:
                            raise ValueError("Response exceeds reference size")
                        out.write(chunk)
                return
    raise ValueError("Too many reference redirects")


def fetch(host, path):
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        pending = Path(folder) / NAME
        download(RAW[host], pending)
        if not valid(pending):
            raise ValueError("Wrong size or SHA-256")
        # Publish the verified file atomically without replacing an existing file.
        if os.name == "nt":
            pending.rename(path)
        else:
            os.link(pending, path)


def ensure(workspace, language):
    path = workspace.resolve() / "examples" / NAME
    lang = language.lower().replace("_", "-")
    hosts = list(RAW)
    if lang in ("zh-cn", "zh-sg") or lang.split("-")[:2] == ["zh", "hans"]:
        hosts.reverse()
    result = {"path": str(path), "errors": {}}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        for host in hosts:
            if valid(path):
                return dict(result, status="cached")
            if path.exists() or path.is_symlink():
                raise FileExistsError("Local file differs. Preserve it and resolve the conflict first.")
            try:
                fetch(host, path)
                return dict(result, status="downloaded", source=host)
            except (OSError, HTTPException, ValueError) as error:
                result["errors"][host] = str(error)
        if valid(path):
            return dict(result, status="cached")
    except OSError as error:
        result["errors"]["local"] = str(error)
    return dict(
        result,
        status="manual",
        instruction=f"Open either examples directory, select {NAME}, download it and save it to {path}",
        urls=[f"https://{h}/{REPO}/tree/master/examples" for h in hosts],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--language", default="en", help="Use zh-Hans for a Simplified Chinese request.")
    args = parser.parse_args()
    info = ensure(args.workspace, args.language)
    print(json.dumps(info))
    raise SystemExit(int(info["status"] == "manual"))
