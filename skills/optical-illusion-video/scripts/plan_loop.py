"""Check timing only. Propose loop options without modifying the scene or choosing one."""

import argparse
import json
from fractions import Fraction
from math import lcm


def plan(seconds, fps, periods):
    target = seconds * fps
    # For a reduced period a/b, an integer frame count must be divisible by a.
    step = lcm(*(p.numerator for p in periods))
    exact = max(1, round(target / step)) * step
    n = max(1, round(target))
    adjusted = []
    for p in periods:
        cycles = max(1, round(n / p))
        adjusted.append(
            {
                "input_period_frames": str(p),
                "cycles": cycles,
                "period_frames": str(Fraction(n, cycles)),
                "rate_change_percent": round(float((p * cycles / n - 1) * 100), 6),
            }
        )
    return {
        "target_frames": str(target),
        "timing_closes": exact == target,
        "preserve_rates": {
            "frames": exact,
            "seconds": str(exact / fps),
            "cycles": [int(exact / p) for p in periods],
        },
        "nearest_frame_count": {
            "frames": n,
            "seconds": str(n / fps),
            "preserves_duration": n == target,
            "independent_tracks": adjusted,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=Fraction, required=True)
    parser.add_argument("--fps", type=Fraction, required=True)
    parser.add_argument("--period", type=Fraction, nargs="+", required=True, help="Cycle lengths in frames")
    args = parser.parse_args()
    if min(args.seconds, args.fps, *args.period) <= 0:
        parser.error("All values must be positive.")
    print(json.dumps(plan(args.seconds, args.fps, args.period), indent=2))
