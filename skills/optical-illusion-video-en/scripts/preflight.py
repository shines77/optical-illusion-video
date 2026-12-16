"""Preflight the local video toolchain. Install only missing dependencies."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

MODULES = {"numpy": "numpy", "cv2": "opencv-python-headless"}


def working(cmd):
    try:
        return (
            subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
            == 0
        )
    except OSError:
        return False


def modules(python):
    return [
        package
        for module, package in MODULES.items()
        if not working([str(python), "-B", "-c", f"import {module}"])
    ]


def binaries(with_audio=False):
    missing = [name for name in ("ffmpeg", "ffprobe") if not working([name, "-version"])]
    if not missing:
        encoders = subprocess.check_output(
            ["ffmpeg", "-hide_banner", "-encoders"], text=True, errors="replace"
        )
        required = ["libx264"] + (["aac"] if with_audio else [])
        available = {parts[1] for parts in map(str.split, encoders.splitlines()) if len(parts) >= 2}
        missing.extend(codec for codec in required if codec not in available)
    return missing


def install_ffmpeg():
    if os.name == "nt":
        cmd = ["winget", "install", "--id", "Gyan.FFmpeg", "--exact", "--silent", "--disable-interactivity"]
    elif shutil.which("brew"):
        cmd = ["brew", "install", "ffmpeg"]
    elif shutil.which("apt-get"):
        cmd = ["apt-get", "install", "-y", "ffmpeg"]
    elif shutil.which("dnf"):
        cmd = ["dnf", "install", "-y", "ffmpeg"]
    elif shutil.which("pacman"):
        cmd = ["pacman", "-S", "--needed", "--noconfirm", "ffmpeg"]
    else:
        raise SystemExit("No supported package manager. Install FFmpeg with ffprobe and libx264, then retry.")
    if not shutil.which(cmd[0]):
        raise SystemExit(f"{cmd[0]} unavailable. Install FFmpeg with ffprobe and libx264, then retry.")
    subprocess.run(cmd, check=True, stdout=sys.stderr)


def ensure_python(env, check_only):
    current = Path(sys.executable)
    local = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not modules(current):
        return current, []
    if local.is_file() and (env / "pyvenv.cfg").is_file():
        python = local
    elif check_only:
        return current, modules(current)
    else:
        if env.exists():
            raise SystemExit(f"Not an isolated environment: {env}. Set --env to a new location.")
        if shutil.which("uv"):
            subprocess.run(["uv", "venv", "--python", str(current), str(env)], check=True, stdout=sys.stderr)
        else:
            venv.create(env, with_pip=True)
        python = local
    packages = modules(python)
    if packages and not check_only:
        if shutil.which("uv"):
            cmd = ["uv", "pip", "install", "--python", str(python)]
        else:
            cmd = [str(python), "-m", "pip", "install"]
        subprocess.run([*cmd, *packages], check=True, stdout=sys.stderr)
        packages = modules(python)
    return python, packages


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check-only", action="store_true", help="Audit without installing")
    ap.add_argument("--with-audio", action="store_true", help="Also require FFmpeg's native AAC encoder")
    ap.add_argument(
        "--env",
        type=Path,
        default=Path.home()
        / ".cache"
        / "optical-illusion-video"
        / f"py{sys.version_info.major}{sys.version_info.minor}",
    )
    args = ap.parse_args()
    if sys.version_info < (3, 10):  # noqa: UP036 - bootstrap also runs on older interpreters
        ap.error("Use Python 3.10 or newer")
    missing = binaries(args.with_audio)
    if missing and not args.check_only:
        install_ffmpeg()
        missing = binaries(args.with_audio)
    python, packages = ensure_python(args.env.absolute(), args.check_only)
    print(
        json.dumps(
            {
                "python": str(python),
                "ffmpeg": shutil.which("ffmpeg"),
                "ffprobe": shutil.which("ffprobe"),
                "missing": missing + packages,
            }
        )
    )
    if missing or packages:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
