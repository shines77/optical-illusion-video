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


def gallop(phase):
    """Return motion labels and the regional displacements used for the stipple field."""
    t = 16 * phase
    a = 2 * pi * phase
    rear = 36 * sin(a - 2.99)
    front = 44 * cos(a - 0.8)
    poll = 45 * cos(a - 0.34)
    surge = 44 + 10 * sin(a - 0.7)
    labels = np.zeros((1080, 1920), np.uint8)

    def fill(points, label=1):
        p = np.rint(points + [surge, 0]).astype(np.int32)
        cv2.fillPoly(labels, [p], label)

    def joint(point, radius, label):
        center = np.rint(point + [surge, 0]).astype(np.int32)
        cv2.circle(labels, tuple(center), radius, label, -1)

    def limb(p, q, radii, label):
        delta = q - p
        normal = delta[::-1] * [-1, 1] / np.linalg.norm(delta)
        u = np.linspace(0, 1, len(radii))[:, None]
        line = p + u * delta
        off = normal * np.array(radii)[:, None]
        fill(np.vstack((line + off, (line - off)[::-1])), label)

    offsets = {}
    for leg, delay, label in [(HIND, 0, 2), (HIND, 2.2, 3), (FORE, 0, 4), (FORE, 2.2, 5)]:
        p, q, r, s = cycle(leg, t - delay).reshape(4, 2)
        # Carry the leg texture with the knee/hock and lower leg.
        pivot = 0.7 * q + 0.3 * r
        # Limit horizontal drift during stance so the leg strokes stay
        # distinct from the leftward scrolling background.
        anchor = 640 if leg is HIND else 1210
        pivot[0] = anchor + 0.80 * (pivot[0] - anchor)
        offsets[label] = np.rint(pivot + [surge, 0]).astype(int)
        s[1] = min(933, s[1])
        if leg is HIND:
            top = np.array([692, 431 + rear])
            limb(top, p, [116, 117, 111, 92, 70], label)
            joint(top + 0.4 * (p - top), 108, label)
            limb(p, q, [67, 64, 52, 39, 32], label)
        else:
            top = np.array([1180, 451 + front])
            limb(top, p, [92, 86, 65, 52], label)
            limb(p, q, [53, 49, 39, 34, 31], label)
        joint(p, 63 if leg is HIND else 51, label)
        joint(q, 34, label)
        limb(q, r, [32, 27, 25, 25, 27], label)
        joint(r, 29, label)
        ankle = 0.51 * r + 0.49 * s
        limb(r, ankle, [27, 23, 25], label)
        if s[1] > 898:
            # Flatten the hoof as it takes weight.
            tilt = np.clip((933 - s[1]) / 35, 0, 1)
            edge = 36 * np.array([1, tilt * (ankle[0] - s[0]) / 46])
            fill(np.array([ankle - [26, 3], ankle + [26, -3], s + edge, s - edge]), label)
        else:
            limb(ankle, s, [26, 32, 36], label)

    def body_y(x):
        return rear + (front - rear) * np.clip((x - 700) / 475, 0, 1)

    def neck_y(x):
        return front + (poll - front) * np.clip((x - 1130) / 300, 0, 1)

    def lifted(points, dy):
        result = points.copy().astype(float)
        result[:, 1] += dy(result[:, 0])
        return result

    fill(lifted(BODY, body_y))
    fill(lifted(NECK, neck_y))
    tilt = 0.105 * sin(a + 0.35)
    turn = np.array([[cos(tilt), sin(tilt)], [-sin(tilt), cos(tilt)]])
    fill((HEAD - [1425, 181]) @ turn + [1425, 181 + poll])

    # The waves travel from the roots to the tips, trailing the stride.
    for i in range(6):
        u = np.linspace(0, 1, 48)
        x = 1420 - 36 * i - (250 + 16 * sin(i)) * u
        y = 171 + 17 * i + (24 + 5 * i) * u + neck_y(x)
        y += u * (24 * sin(3 * i + a) + 24 * np.sin(6 * u - a + i))
        width = (1 - u**2) * 28
        fill(np.vstack((np.c_[x, y - width], np.c_[x, y + width][::-1])))
    for i in range(5):
        u = np.linspace(0, 1, 56)
        x = 629 - (464 - 21 * i + 21 * sin(a + i)) * u
        y = 373 + rear * (1 - u) + 18 * i * u + 150 * u * u - 48 * np.sin(pi * u)
        y += u * (50 * np.sin(6 * u - a) + 19 * np.sin(11 * u - 2 * a + i * 1.6))
        width = 24 * (1 - u**4) + 17 * np.sin(pi * u)
        fill(np.vstack((np.c_[x, y - width], np.c_[x, y + width][::-1])))
    x = np.arange(1920) - round(surge)
    rise = np.where(x < 1130, body_y(x), neck_y(x))
    offsets[1] = (round(surge), np.rint(rise).astype(np.int32))
    return labels, offsets
