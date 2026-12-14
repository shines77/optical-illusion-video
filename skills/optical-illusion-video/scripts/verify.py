"""Check a rendered video against requested dimensions, cadence and duration."""

import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--size", required=True, help="WIDTHxHEIGHT")
    ap.add_argument("--fps", required=True, type=Fraction, help="Exact rate, e.g. 30000/1001")
    ap.add_argument("--seconds", required=True, type=Fraction)
    args = ap.parse_args()
    if args.fps <= 0 or args.seconds <= 0:
        ap.error("Use a positive frame rate and duration.")
    fields = "width,height,codec_name,pix_fmt,avg_frame_rate,nb_read_frames,duration"
    result = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-count_frames",
            "-show_entries",
            f"stream={fields}:format=duration",
            "-of",
            "json",
            str(args.video.resolve()),
        ]
    )
    data = json.loads(result)
    if not data.get("streams"):
        ap.error("No video track")
    v = data["streams"][0]
    print(json.dumps(v, indent=2))
    size = f"{v['width']}x{v['height']}"
    duration = v.get("duration")
    if not duration or duration == "N/A":
        duration = data["format"].get("duration")
    if size != args.size.lower() or Fraction(v["avg_frame_rate"]) != args.fps:
        ap.error("Resolution or average frame rate mismatch.")
    if abs(int(v["nb_read_frames"]) - args.seconds * args.fps) > Fraction(1, 2):
        ap.error("Decoded frame count mismatch.")
    if not duration or duration == "N/A" or abs(Fraction(duration) - args.seconds) * args.fps > 0.501:
        ap.error("Unexpected or unknown video duration.")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(args.video.resolve()),
            "-map",
            "0:v:0",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
