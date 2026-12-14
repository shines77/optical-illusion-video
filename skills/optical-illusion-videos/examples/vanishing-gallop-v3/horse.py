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


def pose(phase, joints=None):
    """A painter-ordered joint hierarchy. Each transform is a 2D rigid isometry."""
    t = 16 * phase
    a = 2 * pi * phase
    rear = 36 * sin(a - 2.99)
    front = 44 * cos(a - 0.8)
    surge = np.array([44 + 10 * sin(a - 0.7), 0])
    pelvis = np.array([692.0, 431 + rear]) + surge
    spine = rotation(np.arctan2(front - rear, 488))

    def trunk(point):
        return pelvis + (np.asarray(point) - [692, 431]) @ spine

    labels = np.zeros((1080, 1920), np.uint8)
    bones = []

    def bone(name, center, axes, extent):
        bones.append((name, center, axes, extent))
        return len(bones)

    def poly(vertices, k):
        cv2.fillPoly(labels, [np.rint(vertices * 16).astype(np.int32)], k, shift=4)

    def disk(center, r, k):
        cv2.circle(labels, tuple(np.rint(center * 16).astype(np.int32)), round(r * 16), k, -1, shift=4)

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

    # A travelling wave through the tail chain. Length is invariant per link.
    root = trunk([626, 365])
    for j in range(8):
        theta = pi + 0.33 - 0.15 * j + 0.32 * cos(0.76 * j - a) + 0.08 * sin(1.5 * j - 2 * a)
        end = root + (52 + 3 * j) * rotation(theta)[0]
        width = [29, 37, 45, 52, 55, 51, 40, 25, 1]
        section(f"tail-{j}", root, end, width[j : j + 2], (105, 70), True, j != 7)
        if j >= 4:
            for sign in (-1, 1):
                hair = root + rotation(theta + sign * 0.44)[0] * 96
                side = width[j] * rotation(theta)[1]
                poly(np.array([root + sign * side * 0.84, root + sign * side * 0.28, hair]), len(bones))
        root = end

    for name, keys, delay in [
        ("far-hind", HIND, 0),
        ("far-fore", FORE, 0),
        ("near-hind", HIND, 2.2),
        ("near-fore", FORE, 2.2),
    ]:
        p, q, r, s = cycle(keys, t - delay).reshape(4, 2) + surge
        s[1] = min(s[1], 933)
        hind = keys is HIND
        start = pelvis if hind else trunk([1180, 451])
        radii = [112, 112, 106, 88, 69] if hind else [90, 84, 64, 53]
        section(name + "-upper", start, p, radii, (245, 136))
        section(name + "-middle", p, q, [67, 64, 52, 39, 32] if hind else [53, 49, 39, 34, 31], (195, 88))
        section(name + "-cannon", q, r, [33, 27, 25, 25, 29], (140, 44))
        ankle = 0.51 * r + 0.49 * s
        section(name + "-pastern", r, ankle, [28, 23, 25], (78, 38))
        # Rotate the shoe into a flat contact pose with a continuous weight.
        load = np.clip((s[1] - 872) / 61, 0, 1)
        load = load * load * (3 - 2 * load)
        theta = (1 - load) * np.arctan2(s[0] - r[0], s[1] - r[1])
        if joints is not None:
            joints[name + "-hoof"] = (ankle, s)
        foot = rotation(-theta)
        k = bone(name + "-hoof", s, foot, (68, 80))
        poly(s + np.array([[-33, 0], [-25, -42], [19, -44], [35, -9], [35, 0]]) @ foot, k)

    k = bone("barrel", trunk([935, 443]), spine, (410, 200))
    poly(trunk(BODY), k)

    shoulder = trunk([1160, 365])
    neck = rotation(0.072 * cos(a + 0.92) - 0.03 * sin(a))

    def cervical(point):
        return shoulder + (np.asarray(point) - [1160, 365]) @ neck

    for j in range(7):
        root = cervical([1420 - 34 * j, 171 + 17 * j])
        angle = pi - 0.15 + 0.16 * sin(a - j * 0.71) + 0.05 * sin(2 * a + j)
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
    return labels, bones


def gallop(phase):
    return pose(phase)
