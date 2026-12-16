"""Opt-in live downloads using the installed skill code. Run directly, outside unittest discovery."""

import argparse
import hashlib
import importlib.util
import os
import shutil
import tempfile
import time
from collections import defaultdict
from contextlib import nullcontext
from pathlib import Path
from statistics import mean
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SITES = {"github.com": "en", "gitee.com": "zh-Hans"}


def load_skill(name):
    script = ROOT / "skills" / name / "scripts/ensure_reference.py"
    spec = importlib.util.spec_from_file_location("reference", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def trial(skill, host, mode, key="video"):
    asset = skill.ASSETS[key]
    lang = SITES[host]
    other = next(site for site in SITES if site != host)
    expected = [("python", host)]
    simulation = nullcontext()
    if mode == "curl":
        # Only Python requests are simulated. Use the real curl executable and both real mirrors.
        simulation = patch.object(skill, "python_request", side_effect=TimeoutError("simulated timeout"))
        expected += [("python", other), ("python", host), ("curl", host)]
    with tempfile.TemporaryDirectory() as folder, simulation:
        workspace = Path(folder)
        target = workspace / "examples" / asset.name
        start = time.monotonic()
        result = skill.ensure(workspace, lang, key)
        elapsed = time.monotonic() - start
        attempts = [(a["method"], a["source"]) for a in result["attempts"]]
        route = " -> ".join(f"{method}/{site}" for method, site in attempts)
        data = target.read_bytes() if target.is_file() else b""
        valid = len(data) == asset.size and hashlib.sha256(data).hexdigest() == asset.sha
        original = ROOT / "examples" / asset.name
        if original.is_file():
            valid = valid and data == original.read_bytes()
        cached = False
        if valid:
            repeat = skill.ensure(workspace, lang, key)
            cached = repeat["status"] == "cached" and not repeat["attempts"]
        ok = (
            attempts == expected
            and result["status"] == "downloaded"
            and result.get("source") == host
            and result.get("method") == mode
            and valid
            and cached
        )
        print(
            f"{'PASS' if ok else 'FAIL'} {elapsed:.2f}s {route} bytes={len(data)} verified={valid} cache={cached}",
            flush=True,
        )
        if not ok:
            print(result["errors"], flush=True)
        return elapsed if ok else None


def main():
    names = ("optical-illusion-video", "optical-illusion-video-en")
    skills = [load_skill(name) for name in names]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset", choices=(*skills[0].ASSETS, *skills[0].GROUPS), default="video")
    parser.add_argument("--count", type=int, default=4, help="Downloads per site and mode (default 4)")
    parser.add_argument(
        "--mode",
        choices=("python", "curl", "both"),
        default="python",
        help="Normal flow, three simulated Python failures followed by real curl, or both",
    )
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    modes = ("python", "curl") if args.mode == "both" else (args.mode,)
    if "curl" in modes and not shutil.which("curl.exe" if os.name == "nt" else "curl"):
        parser.error("The simulated fallback test needs an existing curl executable")
    keys = skills[0].GROUPS.get(args.asset, (args.asset,))
    durations = defaultdict(list)
    for mode in modes:
        for i in range(args.count):
            for j, host in enumerate(SITES):
                k = (i + j) % 2
                for key in keys:
                    print(f"{key} {mode} {i + 1}/{args.count} {names[k]} {host}", flush=True)
                    value = trial(skills[k], host, mode, key)
                    durations[key, mode, host].append(value)
    for (key, mode, host), values in durations.items():
        passed = [v for v in values if v is not None]
        average = f"{mean(passed):.2f}s" if passed else "n/a"
        print(f"{key} {mode} {host}: {len(passed)}/{len(values)} passed, mean {average}")
    return int(any(None in values for values in durations.values()))


if __name__ == "__main__":
    raise SystemExit(main())
