"""Speckle spacing analysis for DIC images.

Detects speckles (connected components), measures nearest-neighbour spacing
and counts speckles in sliding windows, to check whether a DIC subset size
is large enough to contain enough pattern.

Usage:
    python speckle_analysis.py Image_0000.png [window=60] [stride=20] [threshold=50]
"""
import sys

import cv2
import numpy as np
from scipy.spatial import cKDTree


def analyse(path, window=60, stride=20, threshold=50):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(path)
    h, w = img.shape

    # Speckles are bright blobs on a dark background
    _, binary = cv2.threshold(img, threshold, 255, cv2.THRESH_BINARY)
    n, _, _, centroids = cv2.connectedComponentsWithStats(binary)
    pts = centroids[1:]  # drop background label
    if len(pts) < 2:
        raise RuntimeError("Fewer than 2 speckles detected; adjust threshold.")

    # Nearest-neighbour spacing
    dist, _ = cKDTree(pts).query(pts, k=2)
    nn = dist[:, 1]

    # Speckle count in sliding windows
    tree = cKDTree(pts)
    counts = []
    for y in range(0, h - window + 1, stride):
        for x in range(0, w - window + 1, stride):
            c = tree.query_ball_point([x + window / 2, y + window / 2],
                                      r=window / 2 * np.sqrt(2))
            inside = [i for i in c
                      if x <= pts[i, 0] < x + window and y <= pts[i, 1] < y + window]
            counts.append(len(inside))
    counts = np.array(counts)

    print(f"Image size            : {w} x {h}")
    print(f"Speckles detected     : {len(pts)}")
    print(f"Mean NN spacing       : {nn.mean():.1f} px (median {np.median(nn):.1f})")
    print(f"Empty {window}x{window} windows : {100 * np.mean(counts == 0):.1f} %")
    print(f"Mean speckles/window  : {counts.mean():.1f}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    args = [sys.argv[1]] + [int(a) for a in sys.argv[2:]]
    analyse(*args)
