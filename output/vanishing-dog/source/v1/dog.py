"""Side-on dog gallop. Motion guides use a 240-unit reference width."""

from math import atan2, cos, pi, sin

import cv2 as cv
import numpy as np

W, H = 1920, 1080
SCALE = 7.0
OFFSET = np.array([120.0, -207.0])
STRIDE = 180
GROUND = 170.0
SCROLL = 12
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
            (208, 151),
            (185, 165),
            (166, 165),
            (147, 165),
            (128, 165),
            (112, 159),
            (117, 142),
            (125, 137),
            (132, 143),
            (141, 144),
            (149, 152),
            (164, 143),
            (176, 131),
            (196, 118),
            (219, 109),
            (221, 126),
        ],
    ),
    "near-fore": (
        2.35,
        3.12,
        195.0,
        [
            (224, 115),
            (220, 132),
            (201, 162),
            (183, 165),
            (164, 165),
            (145, 165),
            (126, 158),
            (113, 149),
            (148, 147),
            (162, 149),
            (171, 139),
            (190, 121),
            (206, 108),
            (215, 99),
            (220, 105),
            (220, 109),
        ],
    ),
    "far-hind": (
        8.9,
        3.0,
        118.0,
        [
            (24, 148),
            (40, 154),
            (54, 156),
            (67, 160),
            (86, 159),
            (97, 155),
            (107, 153),
            (116, 153),
            (135, 158),
            (116, 165),
            (97, 165),
            (78, 165),
            (59, 165),
            (33, 152),
            (20, 136),
            (16, 129),
        ],
    ),
    "near-hind": (
        9.95,
        2.9,
        129.0,
        [
            (13, 130),
            (18, 134),
            (32, 145),
            (45, 155),
            (58, 159),
            (73, 159),
            (90, 158),
            (100, 156),
            (116, 152),
            (134, 149),
            (128, 165),
            (109, 165),
            (90, 165),
            (71, 164),
            (44, 150),
            (29, 148),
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


def chain(name, t, base):
    touch, duration, x0, keys = TRACKS[name]
    hind = name.endswith("hind")
    l1, l2, l3, l4 = (24.0, 26.0, 18.0, 8.0) if hind else (22.0, 28.0, 14.5, 8.0)
    rel = (t - touch + 5) % 16 - 5
    gap = max(-rel, rel - duration, 0)
    weight = 1 - smooth(gap / 1.0)
    toe = sample(keys, t)
    planted = np.array([x0 - STEP * rel, 165.0 - 9 * gap * gap])
    toe = toe * (1 - weight) + planted * weight
    toe[1] = min(165, toe[1])
    # Toe angle unwinds into a flat planted paw.
    d = toe - base
    reach = np.linalg.norm(d)
    a = atan2(d[1], d[0])
    normal = 1 if hind else -1
    pad_angle = (a + normal * 0.19) * (1 - smooth((reach - 53) / 27) * 0.05)
    pad_angle *= smooth(gap / (1.7 if rel < 0 else 2.55))
    pad = toe - l4 * vector(pad_angle)
    rel_pad = pad - base
    dist = np.linalg.norm(rel_pad)
    if dist > l1 + l2 + l3 - 0.7:
        dist = l1 + l2 + l3 - 0.7
        pad = base + rel_pad / np.linalg.norm(rel_pad) * dist
        toe = pad + l4 * vector(pad_angle)
    direct = atan2(rel_pad[1], rel_pad[0])
    limit = np.arccos(np.clip((dist**2 + l3 * l3 - (l1 + l2 - 0.55) ** 2) / (2 * dist * l3), -1.0, 1.0))
    # Rear hocks fold behind the knee; the front wrist folds below the elbow.
    fold = 1 - smooth((dist - 36) / 25)
    flex = (0.31 if hind else 0.05) + (0.49 if hind else 0.91) * fold
    if not hind:
        flex *= 0.28 + 0.72 * smooth(gap / 1.35)
    heading = direct - normal * limit * np.tanh(flex / max(limit, 1.0e-6))
    joint = pad - l3 * vector(heading)
    axis = joint - base
    span = np.linalg.norm(axis)
    bend = np.arccos(np.clip((span * span + l1 * l1 - l2 * l2) / (2 * l1 * span), -1.0, 1.0))
    elbow = base + l1 * vector(atan2(axis[1], axis[0]) - normal * bend)
    return np.stack([base, elbow, joint, pad, toe])


def pose(phase, joints=None):
    t = 16 * (phase % 1)
    x, y, X, Y, hx, hy, pitch, tail = sample(BODY, t)
    hip = np.array([x, y])
    chest = np.array([X, Y])
    head = np.array([hx, hy])
    labels = np.zeros((H, W), np.uint8)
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

    def poly(v, k):
        cv.fillPoly(labels, [np.rint((np.array(v) * SCALE + OFFSET) * 16).astype("i")], k, shift=4)

    def contour(points, k):
        for _ in range(2):
            other = np.roll(points, -1, axis=0)
            points = np.stack((0.8 * points + 0.2 * other, 0.2 * points + 0.8 * other), axis=1).reshape(-1, 2)
        poly(points, k)

    def disk(center, r, k):
        cv.circle(
            labels,
            tuple(np.rint((center * SCALE + OFFSET) * 16).astype("i")),
            round(r * SCALE * 16),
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
    p = hip + [-4, -12]
    widths = [5, 6.1, 7.6, 8.2, 7.7, 6.7, 5.6, 4.1, 0.4]
    for i in range(8):
        curl = 0.26 + 0.40 * sin(2 * pi * (phase - 0.4))
        angle = (
            pi
            + np.deg2rad(tail + 4 + 5 * cos(phase * 2 * pi - 1.6))
            + curl * (i / 3.5 - 1)
            + 0.19 * cos(i * 0.95 - phase * 2 * pi + 1.4)
        )
        q = p + 8.3 * vector(angle)
        segment("tail-" + str(i), p, q, widths[i : i + 2])
        p = q

    def limb(name):
        path = chain(name, t, hip if name.endswith("hind") else chest)
        hind = name.endswith("hind")
        profiles = (
            ([15, 16, 13, 9], [9.5, 8, 5.8, 5.2], [5.3, 4.7, 4.5], [4.4, 5.0, 4.4])
            if hind
            else ([12, 11.5, 9.2, 7.5], [7.6, 6, 5, 4.4], [4.6, 4, 3.8], [4.0, 5.0, 4.0])
        )
        for j, r in enumerate(profiles):
            segment(f"{name}-{j}", path[j], path[j + 1], r)

    limb("far-hind")
    limb("far-fore")
    # Separate abdomen, ribcage, and shoulder for spinal flexion.
    arch = 8 + 8 * u
    curve = []
    for j in range(5):
        f = j / 4
        curve.append(hip + (chest - hip) * f + [0, -arch * sin(f * pi)])
    for j in range(4):
        segment("spine-" + str(j), curve[j], curve[j + 1], [18, 14, 15, 18, 19][j : j + 2])
    segment("thorax", chest + [-23, -3], chest + [0, 3], [16, 20, 19])
    segment("neck", chest, head, [19, 17, 15, 14])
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
    angle = pi + 0.30 + 0.34 * cos(2 * pi * phase - 0.36)
    tip = root + 26 * vector(angle)
    k = link("ear", root, tip)
    contour(root + np.array([[-5, -6], [3, -9], [17, -6], [28, 0], [22, 4], [11, 6], [0, 6]]) @ rot(angle), k)
    limb("near-hind")
    limb("near-fore")
    return labels, bones
