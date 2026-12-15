"""Check every pose, including the transition from the final frame to frame zero."""

import cv2
import numpy as np
from horse import pose


def audit():
    tracks = {}
    for frame in range(180):
        joints = {}
        labels, bones = pose(frame / 180, joints)
        assert len(bones) == 38 and labels[934:].max() == 0, frame
        assert cv2.connectedComponents(np.uint8(labels != 0))[0] == 2, frame
        for k, (name, origin, R, extent) in enumerate(bones, 1):
            assert np.allclose(R @ R.T, np.eye(2))
            box = int(np.linalg.norm(extent)) + 30
            x, y = np.rint(origin).astype(int)
            left, top = max(0, x - box), max(0, y - box)
            yy, xx = np.nonzero(labels[top : y + box, left : x + box] == k)
            if len(yy):
                local = (np.stack([xx + left, yy + top], axis=1) - origin) @ R.T
                assert np.all(np.abs(local).max(axis=0) <= extent), (name, frame)
        for name, (p, q) in joints.items():
            tracks.setdefault(name, []).append([p, q])
    for name, samples in tracks.items():
        if not name.startswith(("near", "far")):
            continue
        z = np.asarray(samples)
        axis = z[:, 1] - z[:, 0]
        length = np.linalg.norm(axis, axis=1)
        angles = np.degrees(np.arctan2(axis[:, 0], axis[:, 1]))
        speed = np.abs((angles - np.roll(angles, 1) + 180) % 360 - 180)
        assert np.ptp(length) < 1e-6 and speed.max() < 7, (name, speed.max())
        print(f"{name:21s} length {length.mean():6.2f} px   peak rotation {speed.max():5.2f} deg/frame")
        if name.endswith("hoof"):
            hind = "hind" in name
            rel = (np.arange(180) * 16 / 180 - (9 if hind else 0) - (2.2 if "near" in name else 0)) % 16
            down = rel <= (3.75 if hind else 3.45)
            target = np.column_stack([(1000 if hind else 1424) - 116 * rel, np.full(180, 933.0)])
            gap = np.linalg.norm(z[down, 1] - target[down], axis=1)
            assert gap.max() < 1e-4
            print(f"  planted frames {down.sum()}, max error {gap.max():.8f} px")
    assert np.array_equal(pose(0)[0], pose(1)[0])
    print("PASS: 180 poses, 20 fixed leg segments, contact, connectivity, rotation, field bounds and loop")


if __name__ == "__main__":
    audit()
