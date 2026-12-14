"""Plan a video revision without writing files, or reserve a confirmed revision."""

import argparse
import json
import re
from pathlib import Path


def next_version(folder):
    used = set()
    if folder.exists():
        for item in folder.iterdir():
            if item.is_dir():
                if item.name in {"assets", "source", "analysis", "frames", "scripts", "images", "videos"}:
                    for child in item.iterdir():
                        match = re.fullmatch(r"v([0-9]+)", child.name, re.IGNORECASE)
                        if match:
                            used.add(int(match[1]))
                name = item.name
            else:
                name = item.stem
            match = re.search(r"(?:^|[-_.])v([0-9]+)$", name, re.IGNORECASE)
            if match:
                used.add(int(match[1]))
    return f"v{max(used, default=0) + 1}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("title", help="Single directory name under output/")
    ap.add_argument("--reserve", metavar="vN", help="Create only the confirmed, unused revision")
    args = ap.parse_args()
    if not re.fullmatch(r"[\w-]+", args.title) or re.fullmatch(
        r"con|prn|aux|nul|com[1-9]|lpt[1-9]", args.title, re.IGNORECASE
    ):
        ap.error("Use one title made of letters, numbers, underscores and hyphens.")
    folder = Path("output") / args.title
    root = folder.parent.resolve()
    if folder.resolve().parent != root or (folder.exists() and not folder.is_dir()):
        ap.error("Expected a video folder directly under output/")
    rev = next_version(folder)
    paths = {name: folder / name / rev for name in ("source", "assets", "analysis")}
    movie = folder / f"{args.title}-{rev}.mp4"
    if args.reserve is not None:
        if args.reserve != rev:
            ap.error(f"Next free revision is {rev}. Confirm the new revision before reserving.")
        for path in paths.values():
            if path.resolve().parent.parent != folder.resolve() or path.exists():
                ap.error(f"Unavailable revision directory: {path}")
        try:
            paths["source"].mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            ap.error("Revision already reserved. Check the history again.")
    print(json.dumps(dict(version=rev, video=movie, **paths), default=str, ensure_ascii=False))


if __name__ == "__main__":
    main()
