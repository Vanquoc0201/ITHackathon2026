"""Kiểm tra kết quả sau làm tròn, độc lập với bước xếp."""

import math
from collections import Counter

import numpy as np
import shapely
from shapely.geometry import Polygon

GAP = 1.0
ANGLES = (0, 90, 180, 270)


def validate(data, records):
    # Kiểm tra trên chính tọa độ đã làm tròn và lưu trong JSON.
    expected = {p["id"]: p["quantity"] for p in data["pieces"]}
    originals = {p["id"]: np.array(p["vertices"], dtype=float) for p in data["pieces"]}
    counts, polygons = {}, []
    eps = 1e-6
    for p in records:
        name = p["piece_id"]
        counts.setdefault(p["set_id"], Counter())[name] += 1
        src, xy = originals[name], np.array(p["vertices"], dtype=float)
        if xy.shape != src.shape or not np.isfinite(xy).all():
            raise ValueError(f"{name} sai số đỉnh hoặc tọa độ")
        if np.any(xy < -eps) or np.any(xy > np.array([data["L"], data["W"]]) + eps):
            raise ValueError(f"{name} vượt mép vải")
        base = src - src[0]
        for _ in ANGLES:
            if np.linalg.norm(xy - xy[0] - base, axis=1).max() <= eps:
                break
            base = np.column_stack((-base[:, 1], base[:, 0]))
        else:
            raise ValueError(f"{name} sai hình dạng hoặc góc xoay")
        poly = Polygon(xy)
        if not poly.is_valid or poly.area <= 0:
            raise ValueError(f"{name} là đa giác lỗi")
        polygons.append(poly)
    if set(counts) != set(range(1, len(counts) + 1)) or any(
        dict(c) != expected for c in counts.values()
    ):
        raise ValueError("Có bộ thiếu hoặc dư mảnh")
    gap = None
    if len(polygons) > 1:
        shapes = np.asarray(polygons, dtype=object)
        tree = shapely.STRtree(shapes)
        for radius in (8, 32, 128, 512, math.hypot(data["L"], data["W"])):
            i, j = tree.query(shapes, predicate="dwithin", distance=radius)
            take = i < j
            if take.any():
                gap = float(shapely.distance(shapes[i[take]], shapes[j[take]]).min())
                break
        if gap is None or gap < GAP:
            raise ValueError(f"Khe cắt không đạt: {gap} mm")
    return len(counts), gap
