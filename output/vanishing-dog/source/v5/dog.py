"""Side-on dog gallop. Motion guides use a 240-unit reference width."""

from math import atan2, cos, pi, sin
from pathlib import Path

import cv2 as cv
import numpy as np

W, H = 1920, 1080
SCALE = 7.0
OFFSET = np.array([120.0, -207.0])
GUIDE_PERIOD = 168.8
STRIDE = 180
CYCLES = 5
FRAMES = STRIDE * CYCLES
GROUND = 170.0
SCROLL = 12.8 * GUIDE_PERIOD / STRIDE
STEP = SCROLL * STRIDE / (16 * SCALE)
# Hip, shoulder, head hinge, muzzle pitch, tail heading (left is zero).
BODY = np.array(
    [
        [76, 100, 159, 102, 183, 76, 8, 10],
        [77, 104, 159, 108, 183, 81, 12, 16],
        [80, 108, 158, 111, 181, 85, 13, 23],
        [84, 110, 156, 112, 179, 86, 9, 29],
        [89, 111, 152, 111, 175, 84, 3, 37],
        [95, 111, 148, 108, 173, 79, -4, 43],
        [101, 110, 144, 104, 171, 73, -8, 44],
        [106, 108, 142, 99, 169, 68, -9, 41],
        [110, 106, 141, 96, 167, 65, -5, 35],
        [108, 110, 143, 95, 168, 67, 1, 24],
        [101, 113, 146, 96, 170, 68, 4, 11],
        [95, 114, 149, 96, 172, 68, 4, 7],
        [89, 111, 153, 95, 176, 67, 1, 8],
        [83, 107, 156, 95, 179, 66, 3, 9],
        [78, 103, 158, 96, 181, 68, 7, 9],
        [76, 100, 159, 99, 182, 72, 10, 9],
    ],
    float,
)

# Touchdown, stance duration, contact X, toe guides for the airborne phases.
TRACKS = {
    "far-fore": (
        1.15,
        2.92,
        183.0,
        [
            (209, 151),
            (185, 165),
            (166, 165),
            (147, 165),
            (128, 165),
            (118, 160),
            (126, 146),
            (129, 137),
            (137, 143),
            (149, 145),
            (151, 150),
            (162, 144),
            (176, 131),
            (190, 117),
            (206, 110),
            (221, 122),
        ],
    ),
    "near-fore": (
        2.35,
        3.12,
        195.0,
        [
            (224, 110),
            (221, 135),
            (201, 162),
            (183, 165),
            (164, 165),
            (145, 165),
            (129, 157),
            (144, 150),
            (154, 153),
            (165, 144),
            (175, 134),
            (190, 121),
            (206, 108),
            (215, 99),
            (221, 103),
            (219, 102),
        ],
    ),
    "far-hind": (
        8.9,
        3.0,
        118.0,
        [
            (26, 147),
            (41, 156),
            (54, 160),
            (67, 161),
            (86, 159),
            (96, 153),
            (110, 149),
            (120, 146),
            (134, 156),
            (116, 165),
            (97, 165),
            (78, 165),
            (59, 165),
            (36, 149),
            (22, 135),
            (17, 129),
        ],
    ),
    "near-hind": (
        9.95,
        2.9,
        129.0,
        [
            (15, 130),
            (18, 134),
            (33, 145),
            (43, 155),
            (58, 159),
            (72, 158),
            (88, 157),
            (104, 155),
            (115, 152),
            (135, 149),
            (128, 165),
            (109, 165),
            (90, 165),
            (71, 164),
            (47, 158),
            (30, 148),
        ],
    ),
}
TRACKS = {k: (a, b, c, np.array(d, float)) for k, (a, b, c, d) in TRACKS.items()}


def sample(keys, t):
    i = int(np.floor(t))
    u = t - i
    a, b, c, d = keys[np.arange(i - 1, i + 3) % len(keys)]
    return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def rot(a):
    return np.array([[cos(a), sin(a)], [-sin(a), cos(a)]])


def vector(a):
    return np.array([cos(a), sin(a)])


def smooth(u):
    t = np.clip(u, 0, 1)
    return t * t * (3 - 2 * t)


_file = Path(__file__).with_name("swing.npz")
SWING = dict(np.load(_file))


def chain(name, t, base, correction=None):
    if correction is None:
        correction = sample(SWING[name], 2 * t) if SWING else np.zeros(4)
    dx, dy, dtheta, droll = correction
    touch, duration, x0, keys = TRACKS[name]
    hind = name.endswith("hind")
    l1, l2, l3, l4 = (24.0, 26.0, 18.0, 8.0) if hind else (22.0, 28.0, 14.5, 8.0)
    rel = (t - touch + 5) % 16 - 5
    gap = max(-rel, rel - duration, 0)
    weight = 1 - smooth(gap / 1.0)
    toe = sample(keys, t) + [dx, dy]
    collect = np.exp(-(((t % 16 - 6.75) / 0.92) ** 2))
    if name == "near-fore":
        toe += [5 * collect, 1 * collect]
    if name == "far-fore":
        toe += [2.5 * collect, -3 * collect]
    if name == "far-hind":
        toe -= [1.8 * collect, 0]
    # Recover the two wrists at different heights, leaving an opening under the belly.
    # The stance blend below always overrides these airborne guides.
    gather = np.exp(-(((t - 7.55) / 1.55) ** 2))
    spread = np.exp(-(((t - 7.9) / 1.12) ** 2))
    toe += (
        0.53
        * gather
        * np.array(
            {
                "far-fore": [3.2, -6.0],
                "near-fore": [7.8, -3.5],
                "far-hind": [-3.5, 3.8],
                "near-hind": [-4.5, 2.0],
            }[name]
        )
    )
    # Pass the near rear toes behind the far wrist just before hind touchdown.
    passing = np.exp(-(((t - 9.12) / 0.49) ** 2))
    if name == "near-hind":
        toe += passing * np.array([-1.35, 1.25])
    if name == "far-fore":
        toe += passing * np.array([1.6, -0.8])
        dtheta += 0.08 * spread
        droll += 0.17 * spread
    if name == "near-fore":
        dtheta -= 0.08 * spread
        droll -= 0.18 * spread
    # During collection leave a clear slot between the two wrists and hocks.
    # These airborne offsets fade before contact and never shift a support point.
    collect = np.exp(-(((t - 7.35) / 1.28) ** 2))
    offset, bend, roll = {
        "near-fore": ([3.0, -1.2], -0.09, -0.12),
        "far-fore": ([0.8, -2.7], 0.16, 0.12),
        "near-hind": ([-2.8, 0.5], -0.12, 0.10),
        "far-hind": ([-0.9, 2.3], 0.08, -0.12),
    }[name]
    toe += np.array(offset) * collect
    dtheta += bend * collect
    droll += roll * collect
    planted = np.array([x0 - STEP * rel, 165.0 - 9 * gap * gap])
    toe = toe * (1 - weight) + planted * weight
    toe[1] = min(165, toe[1])
    # Toe angle unwinds into a flat planted paw.
    d = toe - base
    reach = np.linalg.norm(d)
    a = atan2(d[1], d[0])
    normal = 1 if hind else -1
    pad_angle = (a + normal * 0.19) * (1 - smooth((reach - 53) / 27) * 0.05)
    pad_angle += droll
    pad_angle *= smooth(gap / (1.7 if rel < 0 else (3.25 if hind else 2.55)))
    # Roll from the pad to the anchored toe. Keep the ball of the paw on the ground.
    load = smooth((rel + 0.7) / 0.65) * (1 - smooth((rel + 0.05) / 0.82))
    lift = smooth((rel - duration + 1.35) / 1.35) * (1 - smooth((rel - duration) / 1.05))
    pad_angle += np.deg2rad(16 * load + (36 if hind else 32) * lift)
    pad = toe - l4 * vector(pad_angle)
    rel_pad = pad - base
    dist = np.linalg.norm(rel_pad)
    bound = l1 + l2 + l3 - 0.7
    ease = 3.5 * smooth(gap / 0.5)
    if dist > bound - ease:
        # Ease towards maximum reach before touchdown without changing the planted target.
        dist = bound if ease < 1e-6 else bound - ease * np.exp(-(dist - bound + ease) / ease)
        pad = base + rel_pad / np.linalg.norm(rel_pad) * dist
        toe = pad + l4 * vector(pad_angle)
    direct = atan2(rel_pad[1], rel_pad[0])
    limit = np.arccos(np.clip((dist**2 + l3 * l3 - (l1 + l2 - 0.55) ** 2) / (2 * dist * l3), -1.0, 1.0))
    # Rear hocks fold behind the knee; the front wrist folds below the elbow.
    fold = 1 - smooth((dist - 33) / 27)
    flex = (0.17 if hind else 0.04) + (0.47 if hind else 0.78) * fold
    if not hind:
        flex *= 0.28 + 0.72 * smooth(gap / 1.35)
    flex = max(-0.08, flex + dtheta)
    if name == "far-fore":
        flex -= 0.35 * np.exp(-(((t % 16 - 13.2) / 0.84) ** 2))
    heading = direct - normal * limit * np.tanh(flex / max(limit, 1.0e-6))
    joint = pad - l3 * vector(heading)
    axis = joint - base
    span = np.linalg.norm(axis)
    bend = np.arccos(np.clip((span * span + l1 * l1 - l2 * l2) / (2 * l1 * span), -1.0, 1.0))
    elbow = base + l1 * vector(atan2(axis[1], axis[0]) - normal * bend)
    return np.stack([base, elbow, joint, pad, toe])


# Projected tail landmarks from the reference. Near the root the body occludes the centerline.
# First two columns give the tip. The next six ordinates advance towards the hip.
TAIL = np.array(
    [
        [9, 72, 75, 77, 78, 79, 81, 83],
        [8, 68, 71, 75, 75, 75, 80, 85],
        [8, 65, 69, 73, 73, 73, 77, 85],
        [10, 61, 65, 70, 71, 72, 79, 88],
        [11, 51, 56, 64, 67, 72, 79, 88],
        [14, 42, 47, 58, 64, 71, 79, 88],
        [18, 38, 43, 56, 67, 73, 80, 87],
        [21, 42, 47, 60, 72, 78, 83, 90],
        [23, 52, 57, 71, 82, 86, 88, 92],
        [21, 68, 73, 87, 96, 100, 98, 100],
        [18, 83, 87, 99, 107, 109, 106, 105],
        [14, 88, 92, 102, 107, 108, 106, 105],
        [11, 85, 89, 97, 100, 100, 100, 102],
        [9, 81, 85, 91, 93, 92, 93, 97],
        [8, 76, 80, 85, 86, 87, 91, 92],
        [8, 74, 78, 81, 83, 84, 86, 88],
    ],
    dtype=float,
)


def tail_chain(hip, t):
    x, y, *ys = sample(TAIL, t)
    anchor = hip + [-5, -14]
    guides = np.vstack(([x, y], np.column_stack((np.linspace(x + 3, hip[0] - 20, 6), ys)), anchor))
    # Smooth the digitized guides and resample by projected arc length.
    for _ in range(3):
        a, b = guides[:-1], guides[1:]
        guides = np.vstack(
            (
                guides[:1],
                np.stack((0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b), axis=1).reshape(-1, 2),
                guides[-1:],
            )
        )
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(guides, axis=0), axis=1))]
    return np.array([np.interp(np.linspace(d[-1], 0, 11), d, axis) for axis in guides.T]).T


def flight_guide(f, near):
    # Phase relative to F000. The source gives us a silhouette, not the actual joint angles.
    # Keyframes: elbow flexion, wrist return, paw roll relative to axis, paw offset x/y.
    knots = np.array([-55.0, -32.0, -20.0, -13.8, -6.0, 0.0, 8.0, 15.0, 23.0, 36.0, 52.0, 72.0])
    if near:
        values = [
            [32, 22, 12, 0, 0],
            [32, 21, 9, -1, 1],
            [27, 19, 10, -2, 0.5],
            [23, 16, 8, -1, -1],
            [19, 12, 3, -1, 1],
            [16, 9, -3, -2, 2.5],
            [13, 7, -5, -1, 1.5],
            [16, 9, -4, 0, 0],
            [20, 12, 0, 0, 0],
            [23, 15, 0, 0, 0],
            [19, 10, 0, 0, 0],
            [19, 10, 0, 0, 0],
        ]
    else:
        values = [
            [35, 24, 15, 0, 0],
            [29, 22, 13, -3, 2],
            [24, 18, 9, -3, 1],
            [17, 10, 0, -2, -2],
            [13, 7, -6, -1, -1],
            [12, 6, -8, 0, 0],
            [17, 10, -4, 0, 0],
            [22, 14, 0, 0, 0],
            [24, 15, 0, 0, 0],
            [20, 12, 0, 0, 0],
            [20, 12, 0, 0, 0],
            [20, 12, 0, 0, 0],
        ]
    # Interpolate in frame time including the cycle seam, with continuous tangents.
    values = np.asarray(values, dtype=float)
    i = int(np.clip(np.searchsorted(knots, f) - 1, 0, len(knots) - 2))
    u = float(np.clip((f - knots[i]) / (knots[i + 1] - knots[i]), 0.0, 1.0))
    lo = max(i - 1, 0)
    hi = min(i + 2, len(values) - 1)
    b, c = values[i : i + 2]
    dt = knots[i + 1] - knots[i]
    m0 = (c - values[lo]) * dt / (knots[i + 1] - knots[lo])
    m1 = (values[hi] - b) * dt / (knots[hi] - knots[i])
    return b + u * (m0 + u * (3 * (c - b) - 2 * m0 - m1 + u * (2 * (b - c) + m0 + m1)))


def fore_reach(name, t, rest, *, natural=True):
    """Aim from a sliding shoulder. Rebuild backwards to leave planted toes fixed."""
    near = name == "near-fore"
    # Phase in frames around the extended flight, with frame 0 between swing and landing.
    f = (t * GUIDE_PERIOD / 16 + 70) % GUIDE_PERIOD - 70
    start, peak, land, load = (-57.0, -26.0, 21.0, 44.0) if near else (-41.0, -13.0, 8.0, 29.0)
    extend = smooth((f - start) / (peak - start)) * (1 - smooth((f - land) / (load - land)))
    push_start, push_end = (33.0, 71.0) if near else (22.0, 54.0)
    push = smooth((f - push_start) / 13.0) * (1 - smooth((f - push_end + 17.0) / 17.0))
    effort = extend + 0.39 * push
    if effort <= 0:
        return rest
    segments = np.diff(rest, axis=0)
    lengths = np.linalg.norm(segments, axis=1)
    angles = np.arctan2(segments[:, 1], segments[:, 0])
    paw = rest[-1].copy()
    # Extend the silhouette a little before touchdown and keep the two paws readable.
    reach = extend * (1 - smooth((f + 6) / 16.0)) if near else extend * (1 - smooth((f + 16) / 15.0))
    paw += reach * np.array([2.8, 1.0] if near else [1.0, 3.0])
    # Lead with the paw instead of snapping the elbow during the transition to reach.
    lead = np.exp(-(((f + 38.0) / 9.0) ** 2)) if near else np.exp(-(((f + 25.0) / 8.5) ** 2))
    paw += lead * (1 - smooth((f + 12) / 12)) * np.array([3.0, 0.0] if near else [6.0, 5.0])
    if natural:
        elbow, wrist, roll, dx, dy = flight_guide(f, near)
        paw += extend * np.array([dx, dy])
    axis = paw - rest[0]
    aim = atan2(axis[1], axis[0])
    if natural:
        aim += np.deg2rad(roll)
    flatten = smooth((f - land + 10) / 12.0)
    angles[3] += extend * (1 - flatten) * (aim - angles[3])
    pad = paw - lengths[3] * vector(angles[3])
    delta = pad - rest[0]
    theta = atan2(delta[1], delta[0])
    # Stagger the roots slightly in profile to avoid a single merged bar in flight.
    theta += reach * (0.015 if near else -0.060)
    # Let the wrist follow through before the shoulder settles under load.
    theta -= 0.075 * np.exp(-(((f - land - 7.0) / 8.0) ** 2))
    curl = 0.82 + 0.5 * smooth(abs(f + 10.0) / 24.0)
    target = theta + curl * np.deg2rad([1.85, -1.55, 0.2])
    if natural:
        # Let the elbow hang below the line of reach, while the wrist leads slightly.
        # Recenter around the original direction so that the shoulder stays on the trunk.
        bends = np.deg2rad([elbow, 0.0, wrist])
        bend_axis = atan2(lengths[:3] @ np.sin(bends), lengths[:3] @ np.cos(bends))
        target = theta + bends - bend_axis
    angles[:3] += effort * (target - angles[:3])
    edges = lengths[:, None] * np.column_stack((np.cos(angles), np.sin(angles)))
    return np.vstack((paw - np.cumsum(edges[::-1], axis=0)[::-1], paw))


def pose(phase, joints=None, extend=True, *, natural=True, mask_scale=1, bounds=None):
    """Supersample only visibility. Joint and material coordinates stay in output pixels."""
    if mask_scale not in (1, 2, 4):
        raise ValueError("Use a mask scale of 1, 2 or 4.")
    t = 16 * (phase % 1)
    x, y, X, Y, hx, hy, pitch, _ = sample(BODY, t)
    hip = np.array([x, y])
    chest = np.array([X, Y])
    head = np.array([hx, hy])
    labels = np.zeros((H * mask_scale, W * mask_scale), np.uint8)
    bones = []

    def link(name, p, q, extra=20):
        angle = atan2(*(q - p)[::-1])
        basis = rot(angle)
        if joints is not None:
            joints[name] = (p * SCALE + OFFSET, q * SCALE + OFFSET)
        bones.append(
            (
                name,
                (p + q) * (0.5 * SCALE) + OFFSET,
                basis,
                (int(extra * SCALE + 210), int(extra * SCALE + 42)),
            )
        )
        return len(bones)

    def pixels(v):
        # Align pixel centers for area sampling, including at shared joints.
        points = (np.asarray(v) * SCALE + OFFSET) * mask_scale + (mask_scale - 1) * 0.5
        return np.rint(points * 16).astype("i")

    def include(k, lo, hi):
        if bounds is not None:
            x, y = np.maximum(lo // 16 - 2, 0)
            r, b = np.minimum(hi // 16 + 3, labels.shape[::-1])
            a, c, d, e = bounds.get(k, (x, y, r, b))
            bounds[k] = (min(a, x), min(c, y), max(d, r), max(e, b))

    def poly(v, k):
        pts = pixels(v)
        if bounds is not None:
            include(k, pts.min(axis=0), pts.max(axis=0))
        cv.fillPoly(labels, [pts], k, shift=4)

    def contour(points, k):
        for _ in range(2):
            other = np.roll(points, -1, axis=0)
            points = np.stack((0.8 * points + 0.2 * other, 0.2 * points + 0.8 * other), axis=1).reshape(-1, 2)
        poly(points, k)

    def disk(center, r, k):
        if bounds is not None:
            pt = pixels(center)
            radius = round(r * SCALE * 16 * mask_scale)
            include(k, pt - radius, pt + radius)
        cv.circle(
            labels,
            tuple(pixels(center)),
            round(r * SCALE * 16 * mask_scale),
            k,
            -1,
            shift=4,
        )

    def segment(name, p, q, radii, cap=True):
        k = link(name, p, q, max(radii) + 2)
        line = p + np.linspace(0, 1, len(radii))[:, None] * (q - p)
        width = np.array(radii)[:, None] * bones[-1][2][1]
        poly(np.vstack((line + width, (line - width)[::-1])), k)
        disk(p, radii[0], k)
        if cap:
            disk(q, radii[-1], k)
        return k

    # Arched, shortening back and the travelling wave of the tail.
    u = 0.5 - 0.5 * cos(phase * 2 * pi)
    path = tail_chain(hip, t)
    widths = [5.8, 6.5, 7.0, 7.8, 8.3, 8.6, 8.6, 8.1, 7.4, 5.2, 0.7]
    for i in range(len(path) - 1):
        segment("tail-" + str(i), path[i], path[i + 1], widths[i : i + 2])

    def limb(name):
        path = chain(name, t, hip if name.endswith("hind") else chest)
        hind = name.endswith("hind")
        if extend and not hind:
            path = fore_reach(name, t, path, natural=natural)
        profiles = (
            ([15, 15, 12, 8], [8.2, 7, 5.5, 4.8], [5.1, 4.4, 3.9], [3.9, 4.75, 5.0])
            if hind
            else ([9.8, 9.1, 7.4, 6.0], [6.0, 5.4, 4.8, 4.2], [4.2, 3.8, 3.6], [3.6, 4.8, 5.0])
        )
        for j, r in enumerate(profiles):
            segment(f"{name}-{j}", path[j], path[j + 1], r)

    limb("far-hind")
    limb("far-fore")
    # A single rigid frame for the trunk. As the spine rounds, the perimeter
    # closes over the rear flank. No change in material scale or independent
    # translations across ribs, abdomen and pelvis.
    rump = hip + [-1, -7 - 6 * u]
    breast = chest + [1, -4]
    k = link("torso", rump, breast, extra=46)

    def center(f):
        return hip * (1 - f) + chest * f

    # Silhouette samples from the reference. Rump height peaks before mid-flight.
    back = sample(
        np.array(
            [
                [25, 27, 25, 25],
                [26, 29, 25, 24],
                [26, 28, 26, 23],
                [25, 27, 26, 23],
                [26, 30, 29, 26],
                [31, 35, 33, 29],
                [37, 39, 37, 32],
                [40, 41, 38, 35],
                [39, 38, 36, 33],
                [34, 35, 33, 31],
                [28, 29, 29, 29],
                [26, 26, 27, 28],
                [23, 24, 26, 26],
                [24, 25, 26, 26],
                [24, 25, 27, 27],
                [25, 26, 28, 28],
            ],
            float,
        ),
        t,
    )
    load = 2.5 * np.exp(-(((t - 2.85) / 1.55) ** 2))
    contour(
        np.array(
            [
                hip + [-17, -6 - 6 * u],
                hip + [-14, 6 - back[0]],
                hip + [-5, -back[0]],
                center(0.24) + [0, -back[1] - 1],
                center(0.52) + [0, -back[2]],
                center(0.78) + [0, -back[3] + 0.5],
                chest + [7, -23 - 2 * u],
                chest + [17, -14],
                chest + [18, 0],
                chest + [12, 13],
                chest + [3, 19 + load],
                chest + [-6, 18 + load],
                center(0.74) + [0, 13 + 2 * u + load * 0.65],
                center(0.48) + [0, 4 + 4 * u],
                center(0.32) + [0, 2 + 7 * u],
                hip + [9, 10 + 2 * u],
                hip + [-4, 14],
                hip + [-14, 8],
            ]
        ),
        k,
    )
    # Draw back to front. The camera sees the right side of the dog.
    segment("neck", chest + [4, -6], head, [12.3, 15.6, 15.3, 14])
    a = np.deg2rad(pitch)
    basis = rot(a)

    def local(points):
        return head + np.asarray(points) @ basis

    k = link("head", head, local([34, 1]))
    silhouette = [
        (-16, -6),
        (-10, -14),
        (0, -17),
        (10, -16),
        (17, -12),
        (21, -6),
        (35, -6),
        (39, -5),
        (39, 0),
        (37, 4),
        (29, 5),
        (14, 5),
        (12, 10),
        (2, 15),
        (-10, 16),
        (-17, 8),
    ]
    contour(local(silhouette), k)
    # Open lower jaw and a wind-swept ear.
    k = link("jaw", local([5, 9]), local([33, 14]))
    contour(local([(0, 7), (10, 5), (30, 11), (34, 11), (34, 14), (30, 16), (12, 15), (0, 13)]), k)
    root = local([-3, -9])
    lift = sample(
        np.array(
            [0.59, 0.71, 0.65, 0.45, 0.2, 0.04, -0.06, 0.01, 0.1, 0.29, 0.45, 0.4, 0.23, 0.14, 0.16, 0.35]
        ),
        t,
    )
    angle = pi + lift
    tip = root + 30 * vector(angle)
    k = link("ear", root, tip)
    contour(root + np.array([[-5, -6], [3, -9], [17, -6], [31, 0], [24, 4], [11, 6], [0, 6]]) @ rot(angle), k)
    limb("near-hind")
    limb("near-fore")
    return labels, bones
