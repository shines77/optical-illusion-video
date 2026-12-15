"""Parametric side-view gallop. All coordinates use a 1920 x 1080 stage."""

from math import cos, pi, sin

import cv2
import numpy as np

# One row per 1/16 stride. Shoulder/elbow or stifle, knee or hock,
# fetlock, hoof tip. The planted tips travel 116 units per key.
FORE = np.array(
    [
        [1170, 553, 1280, 707, 1351, 854, 1390, 933],
        [1156, 567, 1220, 741, 1237, 879, 1274, 933],
        [1130, 575, 1140, 751, 1117, 883, 1158, 933],
        [1110, 563, 1079, 742, 1011, 877, 1042, 933],
        [1090, 543, 1030, 708, 923, 838, 926, 933],
        [1090, 523, 1045, 690, 904, 752, 854, 828],
        [1100, 505, 1120, 677, 968, 681, 885, 721],
        [1115, 490, 1195, 645, 1045, 619, 957, 638],
        [1140, 483, 1272, 604, 1135, 645, 1045, 658],
        [1160, 476, 1327, 550, 1217, 651, 1124, 680],
        [1177, 477, 1354, 511, 1320, 662, 1243, 717],
        [1193, 482, 1370, 512, 1435, 657, 1390, 739],
        [1200, 495, 1374, 541, 1503, 632, 1532, 718],
        [1202, 510, 1370, 576, 1513, 643, 1586, 699],
        [1195, 526, 1351, 615, 1485, 702, 1556, 766],
        [1183, 539, 1320, 661, 1427, 783, 1482, 856],
    ],
    float,
)

HIND = np.array(
    [
        [709, 550, 525, 626, 369, 687, 297, 749],
        [704, 537, 517, 601, 355, 633, 274, 675],
        [706, 525, 516, 589, 351, 611, 268, 638],
        [717, 515, 529, 595, 406, 673, 341, 718],
        [740, 509, 565, 618, 495, 746, 491, 808],
        [778, 508, 632, 635, 619, 795, 665, 855],
        [814, 515, 699, 664, 749, 817, 822, 854],
        [838, 526, 777, 709, 872, 836, 949, 873],
        [851, 543, 837, 734, 948, 846, 1010, 901],
        [843, 561, 826, 751, 925, 874, 982, 933],
        [815, 576, 747, 759, 804, 885, 866, 933],
        [792, 586, 692, 749, 698, 892, 750, 933],
        [767, 592, 648, 740, 590, 887, 634, 933],
        [746, 589, 608, 718, 513, 851, 518, 933],
        [718, 577, 559, 687, 436, 796, 400, 884],
        [710, 564, 538, 657, 393, 741, 335, 813],
    ],
    float,
)


def cycle(keys, t):
    i = int(t % len(keys))
    u = t % 1
    a, b, c, d = keys[np.arange(i - 1, i + 3) % len(keys)]
    return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def path(start, *segments):
    """Chain cubic curves, allowing straight line segments."""
    points = [np.array([start])]
    u = np.linspace(0, 1, 14)[1:, None]
    v = 1 - u
    for seg in segments:
        if len(seg) == 2:
            points.append(np.array([seg]))
        else:
            b, c, d = np.reshape(seg, (3, 2))
            points.append(v**3 * points[-1][-1] + 3 * v * v * u * b + 3 * v * u * u * c + u**3 * d)
    return np.vstack(points)


BODY = path(
    (578, 415),
    (597, 310, 670, 280, 780, 307),
    (923, 351, 970, 295, 1112, 289),
    (1202, 277, 1271, 325, 1282, 413),
    (1303, 508, 1232, 576, 1147, 581),
    (1042, 591, 949, 631, 819, 575),
    (764, 546, 742, 579, 671, 563),
    (598, 545, 557, 485, 578, 415),
)
NECK = path(
    (1050, 313),
    (1184, 271, 1233, 144, 1396, 147),
    (1430, 143, 1462, 145, 1491, 161),
    (1445, 222, 1422, 289, 1350, 341),
    (1288, 390, 1309, 456, 1251, 516),
    (1147, 432),
)
HEAD = path(
    (1374, 213),
    (1389, 179, 1404, 170, 1416, 156),
    (1398, 127, 1400, 106, 1394, 89),
    (1433, 99, 1438, 121, 1448, 139),
    (1457, 99, 1474, 94, 1486, 88),
    (1488, 121, 1483, 133, 1478, 150),
    (1506, 157, 1525, 175, 1536, 202),
    (1547, 240, 1607, 282, 1637, 315),
    (1663, 345, 1630, 358, 1625, 373),
    (1614, 395, 1584, 389, 1575, 373),
    (1556, 351, 1526, 343, 1495, 312),
    (1479, 296, 1472, 292, 1450, 298),
    (1384, 309, 1367, 258, 1374, 213),
)


def rotation(angle):
    return np.array([[cos(angle), sin(angle)], [-sin(angle), cos(angle)]])


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def vectors(angle, length):
    return np.stack((np.sin(angle), np.cos(angle)), axis=-1) * length[:, None]


def leg_chain(start, keys, t, surge, name):
    """Fixed lengths, rest angles from the gesture, and a stance target in camera space."""
    hind = keys is HIND
    length = np.array([162.0, 196.0, 160.0, 45.0, 40.0] if hind else [120.0, 184.0, 160.0, 46.0, 40.0])
    raw = cycle(keys, t).reshape(4, 2) + surge
    delta = np.diff(np.vstack([start, raw]), axis=0)
    angles = np.arctan2(delta[:, 0], delta[:, 1])
    rel = (t - (9 if hind else 0) + 5) % 16 - 5
    d = max(0.0, -rel, rel - (3.75 if hind else 3.45))
    w = 1 - smooth(d / 1.7)
    hoof = angles[-1] * smooth(d / 1.45)
    stance = np.array([((956 if hind else 1380) + 44) - 116 * rel, 933.0])
    # The tip and heel of a rotating hoof must stay above the ground.
    target = raw[-1].copy()
    target[0] += w * (stance[0] - target[0])
    target[1] = min(target[1], 933 - 36 * abs(sin(hoof)))
    target[1] = target[1] * (1 - w) + w * (933 - 78 * d * d)
    target[1] = min(target[1], 933 - 36 * abs(sin(hoof)))
    if not hind and 3.45 < rel < 6.25:
        target[1] -= 12 * sin(pi * (rel - 3.45) / 2.8) ** 2
    # Keep the most flexion at shoulder/stifle and fetlock, away from the loaded knee.
    angles[-1] += w * np.deg2rad(14 if hind else 18)
    angles[0] += w * np.deg2rad(9 if hind else -15)
    angles[1] += w * np.deg2rad(-5 if hind else 5)
    angles[2] += w * np.deg2rad(0 if hind else 4)
    # Adjust only swing targets. Smooth support-limited windows keep touchdown
    # and lift-off positions and velocities tied to the original stance solver.
    frame = ((t + (2.2 if name.startswith("near") else 0)) % 16) * 180 / 16
    for at, half, dx, dy in CLEARANCE.get(name, ()):
        u = ((frame - at + 90) % 180 - 90) / half
        if abs(u) < 1:
            target += np.array([dx, dy]) * cos(pi * u / 2) ** 2 * (1 - w)
    foot = length[-1] * np.array([sin(hoof), cos(hoof)])
    goal = target - foot - start
    reach = np.linalg.norm(goal)
    if reach > length[:-1].sum() - 2:
        goal *= (length[:-1].sum() - 2) / reach
    for _ in range(18):
        v = vectors(angles, length[:-1])
        error = goal - v.sum(axis=0)
        if error @ error < 1e-12:
            break
        jac = np.stack((v[:, 1], -v[:, 0]))
        weighted = jac * np.array([1.4, 1.0, 0.75, 1.5])
        step = weighted.T @ np.linalg.solve(weighted @ jac.T + np.eye(2) * 0.1, error)
        angles += step / max(1, np.max(np.abs(step)) / 0.22)
    points = start + np.cumsum(np.vstack([vectors(angles, length[:-1]), foot]), axis=0)
    return (*points, rotation(-hoof))


CLEARANCE = {
    "far-fore": [(97, 16, 0, 32)],
    "far-hind": [(31, 17, 36, -21), (74, 19, 0, -61)],
    "near-hind": [(103, 14, 0, -16)],
    "near-fore": [(158, 16, 0, -17)],
}


STRIDE, FRAMES = 180, 900
H, W = 1080, 1920


def pose(phase, joints=None, *, mask_scale=1, bounds=None):
    """A painter-ordered joint hierarchy. Each transform is a 2D rigid isometry."""
    phase %= 1
    t = 16 * phase
    a = 2 * pi * phase
    rear = 36 * sin(a - 2.99)
    front = 30 * cos(a - 0.8) - 6
    surge = np.array([44 + 10 * sin(a - 0.7), 0])
    pelvis = np.array([692.0, 431 + rear]) + surge
    spine = rotation(np.arctan2(front - rear, 488))

    def trunk(point):
        return pelvis + (np.asarray(point) - [692, 431]) @ spine

    labels = np.zeros((H * mask_scale, W * mask_scale), np.uint8)
    bones = []

    def bone(name, center, axes, extent):
        # Keep stroke tips and the support of the edge filter inside the material.
        bones.append((name, center, axes, tuple(v + 48 for v in extent)))
        return len(bones)

    def pixels(v):
        # Align pixel centers for area sampling, including at shared joints.
        points = np.asarray(v) * mask_scale + (mask_scale - 1) * 0.5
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
        cv2.fillPoly(labels, [pts], k, shift=4)

    def disk(center, r, k):
        point = pixels(center)
        radius = round(r * 16 * mask_scale)
        include(k, point - radius, point + radius)
        cv2.circle(labels, tuple(point), radius, k, -1, shift=4)

    def section(name, start, end, radii, extent, round_start=True, round_end=True):
        if joints is not None:
            joints[name] = (start, end)
        delta = end - start
        axes = rotation(np.arctan2(delta[1], delta[0]))
        k = bone(name, (start + end) * 0.5, axes, extent)
        line = start + np.linspace(0, 1, len(radii))[:, None] * delta
        side = np.asarray(radii)[:, None] * axes[1]
        poly(np.vstack([line + side, (line - side)[::-1]]), k)
        if round_start:
            disk(start, radii[0], k)
        if round_end:
            disk(end, radii[-1], k)
        return k

    def split_joint(a, b, c, radius, proximal, distal):
        # In the round joint cap, each half follows the adjoining segment.
        forward = (b - a) / np.linalg.norm(b - a) + (c - b) / np.linalg.norm(c - b)
        phi = np.arctan2(forward[1], forward[0])
        lateral = np.linspace(phi - pi / 2, phi + pi / 2, 25)
        arc = radius * np.column_stack((np.cos(lateral), np.sin(lateral)))
        poly(b - arc, proximal)
        poly(b + arc, distal)

    # A travelling wave through the tail chain. Length is invariant per link.
    root = trunk([626, 365])
    for j in range(8):
        lag = a - 0.52 * j
        theta = pi + 0.34 - 0.155 * j + 0.29 * cos(lag) - 0.12 * sin(lag - 0.7) + 0.065 * sin(2 * lag + 0.4)
        end = root + (52 + 3 * j) * rotation(theta)[0]
        width = [29, 37, 45, 52, 55, 51, 40, 25, 1]
        section(f"tail-{j}", root, end, width[j : j + 2], (105, 70), True, j != 7)
        if j >= 4:
            for sign in (-1, 1):
                hair = root + rotation(theta + sign * 0.44)[0] * 96
                side = width[j] * rotation(theta)[1]
                poly(np.array([root + sign * side * 0.84, root + sign * side * 0.28, hair]), len(bones))
        root = end

    def limb(name, keys, delay):
        hind = keys is HIND
        start = pelvis if hind else trunk([1180, 451])
        p, q, r, ankle, s, foot = leg_chain(start, keys, t - delay, surge, name)
        radii = [112, 112, 106, 88, 69] if hind else [90, 84, 64, 53]
        section(name + "-upper", start, p, radii, (245, 136))
        upper_id = len(bones)
        section(name + "-middle", p, q, [67, 64, 52, 39, 32] if hind else [53, 49, 39, 34, 31], (195, 88))
        section(name + "-cannon", q, r, [33, 27, 25, 25, 29], (140, 44))
        section(name + "-pastern", r, ankle, [28, 23, 25], (78, 38))
        split_joint(start, p, q, 62 if hind else 50, upper_id, upper_id + 1)
        split_joint(p, q, r, 30, upper_id + 1, upper_id + 2)
        split_joint(q, r, ankle, 27, upper_id + 2, upper_id + 3)
        if joints is not None:
            joints[name + "-hoof"] = (ankle, s)
        k = bone(name + "-hoof", s, foot, (68, 80))
        poly(s + np.array([[-33, 0], [-25, -42], [19, -44], [35, -9], [35, 0]]) @ foot, k)

    limb("far-hind", HIND, 0)
    limb("far-fore", FORE, 0)
    k = bone("barrel", trunk([935, 443]), spine, (410, 200))
    poly(trunk(BODY), k)

    shoulder = trunk([1160, 365])
    neck = rotation(0.072 * cos(a + 0.92) - 0.03 * sin(a))

    def cervical(point):
        return shoulder + (np.asarray(point) - [1160, 365]) @ neck

    for j in range(7):
        root = cervical([1420 - 34 * j, 171 + 17 * j])
        lag = a - 0.38 * j
        angle = pi - 0.13 + 0.14 * sin(lag) + 0.06 * sin(2 * lag - 0.5) - 0.08 * cos(lag - 0.7)
        end = root + (235 + 14 * sin(j)) * rotation(angle)[0]
        section(f"mane-{j}", root, end, [26, 34, 28, 20, 0], (175, 50), True, False)
    k = bone("neck", cervical([1270, 326]), neck, (256, 226))
    poly(cervical(NECK), k)
    poll = cervical([1425, 181])
    head = rotation(0.098 * sin(a + 0.35)) @ neck
    k = bone("head", poll + [94, 46] @ head, head, (186, 192))
    poly(poll + (HEAD - [1425, 181]) @ head, k)
    if joints is not None:
        joints["spine"] = (pelvis, trunk([1180, 451]))
        joints["neck"] = (trunk([1180, 451]), poll)
        joints["head"] = (poll, poll + np.array([178, 157]) @ head)
    limb("near-hind", HIND, 2.2)
    limb("near-fore", FORE, 2.2)
    return labels, bones


def gallop(phase):
    return pose(phase)
