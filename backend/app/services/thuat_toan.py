"""Năm kỹ thuật xếp rập. Không đọc hay ghi tệp, không chứa sẵn tọa độ.

Solver(data).solve() trả về số bộ và danh sách vị trí.
- clustering() phân nhóm theo loại, kích thước và tỷ lệ cạnh.
- pairwise_placement() thử các cặp cùng hướng và đảo 180 độ.
- binary_pitch() chia đôi bước dịch. solve() tìm kiếm thêm theo số bộ.
- pack_vertical(), block(), group_plans() xếp thành dải.
- fill_gaps() cùng các ô trống trong pack_vertical() thực hiện lấp khe.
"""

from __future__ import annotations

import itertools as it
import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
from shapely.geometry import Polygon

ANGLES = (0, 90, 180, 270)
GAP = 1.0
G = GAP + 0.008  # Dự phòng sai số. Cho phép chạm mép vải.
PAD = 0.0001


def rotated(v, i):
    v = np.asarray(v, dtype=float)
    for _ in range(i % 4):
        v = np.column_stack((-v[:, 1], v[:, 0]))
    return v - v.min(0)


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class Band:
    w: float
    h: float
    layout: tuple


# Binary Search: tìm bước dịch để hai đa giác cách nhau ít nhất G.
def binary_pitch(p, q):
    fixed = Polygon(p)
    lo = 0.0
    hi = float(p[:, 1].max()) + G
    for _ in range(26):
        mid = (lo + hi) / 2
        if fixed.distance(Polygon(q + [0, mid])) < G:
            lo = mid
        else:
            hi = mid
    # Tách hộp bao của các cạnh xiên song song nếu cần cho bộ xem thử.
    u = np.roll(p, -1, axis=0) - p
    v = np.roll(q, -1, axis=0) - q
    det = u[:, None, 0] * v[:, 1] - u[:, None, 1] * v[:, 0]
    i, j = np.nonzero((abs(det) < 1e-7) & (np.min(np.abs(u), axis=1)[:, None] > 1e-7))
    if len(i):
        left = np.minimum(p, p + u)[i] - np.maximum(q, q + v)[j] - 0.0005
        right = np.maximum(p, p + u)[i] - np.minimum(q, q + v)[j] + 0.0005
        for _ in range(len(i)):
            overlap = (left[:, 0] <= 0) & (right[:, 0] >= 0) & (left[:, 1] <= hi) & (right[:, 1] >= hi)
            if not overlap.any():
                break
            hi = float(right[overlap, 1].max()) + PAD
    if fixed.distance(Polygon(q + [0, hi + PAD])) < G:
        return float(p[:, 1].max()) + G
    return hi + PAD


class Solver:
    def __init__(self, data):
        self.data = data
        self.pieces = data["pieces"]
        self.ids = range(len(self.pieces))
        self.qty = [p["quantity"] for p in self.pieces]
        self.L, self.W = data["L"] + G, data["W"] + G
        self.forms = {
            (i, a): rotated(p["vertices"], a) for i, p in enumerate(self.pieces) for a in range(4)
        }
        self.dims = [tuple(map(float, self.forms[i, 0].max(0))) for i in self.ids]
        self.areas = [Polygon(p["vertices"]).area for p in self.pieces]
        self.area_kit = sum(a * b for a, b in zip(self.areas, self.qty))
        self.upper = int(data["L"] * data["W"] // self.area_kit)
        self.profile = {}
        self.max_lines = {}
        self.nfills = 0

    def clustering(self):
        """Clustering. Gom các bản sao cùng ID rồi phân nhóm lớn, dài hẹp và nhỏ."""
        self.major = []
        self.thin = []
        self.small = []
        for t, (w, h) in enumerate(self.dims):
            if max(w, h) / min(w, h) >= 6:
                self.thin.append(t)
            elif max(w, h) < 0.06 * self.W:
                self.small.append(t)
            else:
                self.major.append(t)
        # Xét các thứ tự khác nhau vì đổi thứ tự đặt có thể tạo khe trống khác nhau.
        self.orders = [
            sorted(self.ids, key=lambda i: -self.areas[i]),
            sorted(self.ids, key=lambda i: -max(self.dims[i])),
            sorted(self.ids, key=lambda i: -min(self.dims[i])),
            [
                i
                for group in (self.major, self.thin, self.small)
                for i in sorted(group, key=lambda k: -self.areas[k])
            ],
        ]

    def pairwise_placement(self):
        """Pairwise Placement. Thử cặp cùng hướng và cặp đảo 180° trên cả hai trục."""
        for i in self.ids:
            options = []
            for axis in (0, 1):
                p, q = self.forms[i, axis], self.forms[i, axis + 2]
                w, h = map(float, p.max(0))
                w += G
                h += G
                d, e = binary_pitch(p, q), binary_pitch(q, p)
                a = axis
                if d > e:
                    a += 2
                    d, e = e, d
                if d + e < h:
                    d = e = h
                same = binary_pitch(p, p)
                if 2 * same < h:
                    same = h
                options.append((a, w, h, d, e, 2))
                if same * 2 < d + e:
                    options.append((axis, w, h, same, same, 0))
            self.profile[i] = options

    # Lane-based Packing. Mỗi cột dùng một hướng hoặc một cặp xen kẽ.
    # Gap Filling. Giữ lại và chia các ô trống trên đầu cột cho các loại tiếp theo.
    def capacities(self, i, space):
        key = (i, space)
        cached = self.max_lines.get(key)
        if cached is not None:
            return cached
        items = []
        for a, w, h, d, e, step in self.profile[i]:
            if h > space:
                continue
            pairs = int((space - h) // (d + e))
            size = 2 * pairs + 1 + int(h + pairs * (d + e) + d <= space)
            items.append((w, h, d, e, step, a, size))
        self.max_lines[key] = items
        return items

    def pack_vertical(self, n, order):
        full = self.W
        remaining = self.L
        tail = 0.0
        gaps = []
        stacks = []
        for i in order:
            left = n * self.qty[i]
            while left:
                best = None
                # Chèn vào các khe trên đầu cột trước khi mở thêm cột mới.
                for k, (x, y, u, v) in enumerate(gaps):
                    for w, h, d, e, s, a, m in self.capacities(i, v):
                        if w > u:
                            continue
                        z = min(m, left)
                        high = h + ((z - 1) // 2) * (d + e) + (1 - z % 2) * d
                        score = (-z, min(u - w, v - high), u * v)
                        if best is None or score < best[0]:
                            best = (score, k, z, a, w, high, d, e, s)
                if best:
                    _, k, z, a, w, high, d, e, s = best
                    x, y, u, v = gaps.pop(k)
                    if u - w > 1:
                        gaps.append((x + w, y, u - w, v))
                else:
                    possible = []
                    for w, h, d, e, s, a, m in self.capacities(i, full):
                        if w > remaining:
                            continue
                        z = min(m, left)
                        high = h + ((z - 1) // 2) * (d + e) + (1 - z % 2) * d
                        # Ưu tiên cột có chi phí bề ngang trung bình thấp.
                        score = (w / z, -high)
                        possible.append((score, z, a, w, high, d, e, s))
                    if not possible:
                        return None
                    _, z, a, w, high, d, e, s = min(possible)
                    x, y, v = tail, 0.0, full
                    remaining -= w
                    tail += w
                if v - high > 1:
                    gaps.append((x, y + high, w, v - high))
                stacks.append((i, a, x, y, z, d, e, s))
                left -= z
        return stacks

    def block(self, t, num, count, turn):
        """Ghép các cột thành một dải. Có thể xoay cả dải một góc 90°."""
        cols = []
        depth = 0.0
        for j in range(count):
            n = num // count + int(j < num % count)
            h, a, w, d, e, step = min(
                (h + (n // 2) * d + ((n - 1) // 2) * e, a, w, d, e, step)
                for a, w, h, d, e, step in self.profile[t]
                if a % 2 == 0
            )
            depth = max(depth, h)
            k = 0.0
            for z in range(n):
                b = (a + step * (z % 2)) % 4
                cols.append((t, (b + 3) % 4, k, j * w) if turn else (t, b, j * w, k))
                k += d if z % 2 == 0 else e
        return Band(depth, count * w, tuple(cols)) if turn else Band(count * w, depth, tuple(cols))

    def group_plans(self, n):
        """Xét cả các cặp loại lớn có thể dùng chung chiều dài dải."""
        single = {}
        for i in self.major:
            num = self.qty[i] * n
            opts = []
            limit = max(
                (m for w, h, d, e, s, a, m in self.capacities(i, self.W) if a % 2 == 0), default=0
            )
            if limit:
                opts.append(self.block(i, num, math.ceil(num / limit), False))
            count = min(num, int(self.W // (self.dims[i][0] + G)))
            if count:
                opts.append(self.block(i, num, count, True))
            if not opts:
                return []
            single[i] = min(opts, key=lambda b: (b.w, b.h))
        plans = [list(single.values())]
        for i, j in it.combinations(self.major, 2):
            if self.qty[i] != self.qty[j]:
                continue
            a, b = self.dims[i][0] + G, self.dims[j][0] + G
            r = min(int(self.W // (a + b)), n * self.qty[i])
            if not r or 2 * r <= min(int(self.W // a), int(self.W // b)):
                continue
            p, q = (self.block(t, n * self.qty[t], r, True) for t in (i, j))
            if min(p.w, q.w) < 0.90 * max(p.w, q.w):
                continue
            mix = Band(
                max(p.w, q.w),
                p.h + q.h,
                p.layout + tuple((t, z, x, y + p.h) for t, z, x, y in q.layout),
            )
            plans.append([mix] + [b for t, b in single.items() if t not in (i, j)])
        room = sum(self.areas[i] * self.qty[i] * n for i in self.thin + self.small)
        return sorted(
            [
                plan
                for plan in plans
                if sum(b.w for b in plan) <= self.L
                and sum(b.w * b.h for b in plan) + room <= self.L * self.W
            ],
            key=lambda plan: sum(b.w for b in plan),
        )

    def bounds(self, bands):
        x = 0.0
        free = []
        body = []
        for band in bands:
            body.extend((i, a, x + u, v) for i, a, u, v in band.layout)
            if self.W > band.h:
                free.append(Box(x, band.h, band.w, self.W - band.h))
            x += band.w
        return body, free, Box(x, 0.0, self.L - x, self.W)

    # Gap Filling. Xếp các mảnh còn lại vào khoảng trống phía trên và cuối tấm.
    def cell(self, t, turn):
        w, h = self.dims[t]
        if turn:
            w, h = h, w
        return w + G, h + G

    def options(self, box, t, need):
        for turn in (0, 1):
            w, h = self.cell(t, turn)
            cols = int(box.w // w)
            rows = int(box.h // h)
            if cols * rows == 0:
                continue
            amount = min(need, cols * rows)
            for nc in sorted({min(amount, cols), math.ceil(amount / rows)}):
                nr = math.ceil(amount / nc)
                yield amount, nc * w, nr * h, nc, turn

    def split(self, box, t, option, vertical):
        num, dx, dy, cols, turn = option
        w, h = self.cell(t, turn)
        layout = [(t, turn, box.x + i % cols * w, box.y + i // cols * h) for i in range(num)]
        free = [
            Box(box.x + dx, box.y, box.w - dx, box.h if vertical else dy),
            Box(box.x, box.y + dy, dx if vertical else box.w, box.h - dy),
        ]
        return layout, [r for r in free if r.w > 0 and r.h > 0]

    def stuff(self, boxes, order, needed, vertical):
        boxes = boxes.copy()
        extras = []
        for t in order:
            while needed[t]:
                best = None
                for idx, box in enumerate(boxes):
                    for opt in self.options(box, t, needed[t]):
                        amount, dx, dy, nc, turn = opt
                        key = (-amount, dx * dy, min(box.w - dx, box.h - dy), turn, nc)
                        if best is None or key < best[0]:
                            best = key, idx, opt
                if best is None:
                    break
                _, idx, opt = best
                placed, new = self.split(boxes.pop(idx), t, opt, vertical)
                boxes += new
                extras += placed
                needed[t] -= len(placed)
        return extras, boxes

    def fill_gaps(self, bands, n):
        # Lấp khe phía trên từng dải, rồi phân cột trong phần vải trống bên phải.
        body, initial, right = self.bounds(bands)
        todo = self.thin + self.small
        for cut in (True, False):
            need = {t: n * self.qty[t] for t in todo}
            extra, boxes = self.stuff(initial, self.thin, need, cut)
            groups = sorted((t for t in todo if need[t]), key=lambda t: -self.areas[t])
            # Thử lấp trực tiếp trước, rồi mới chia cột giữa các loại.
            for order in (groups, list(reversed(groups))):
                left = need.copy()
                pieces, _ = self.stuff(boxes + [right], order, left, cut)
                if not any(left.values()):
                    return body + extra + pieces
            if len(groups) > 4:
                continue
            ways = []
            for t in groups:
                opts = []
                for turn in (0, 1):
                    w, h = self.cell(t, turn)
                    rows = int(right.h // h)
                    if rows < 1:
                        continue
                    for cols in range(1, min(int(right.w // w), math.ceil(need[t] / rows)) + 1):
                        opts.append((cols * w, min(need[t], cols * rows), cols, turn))
                opts.append((0.0, 0, 0, 0))
                ways.append(opts)
            area_box = sum(b.w * b.h for b in boxes)
            feasible = []
            for choice in it.islice(it.product(*ways), 300):
                width = sum(opt[0] for opt in choice)
                if width > right.w:
                    continue
                rest = {t: need[t] - opt[1] for t, opt in zip(groups, choice)}
                area = sum(self.areas[t] * amt for t, amt in rest.items())
                if area > area_box:
                    continue
                if any(
                    rest[t]
                    > sum(max((op[0] for op in self.options(r, t, rest[t])), default=0) for r in boxes)
                    for t in groups
                    if rest[t]
                ):
                    continue
                feasible.append((area, width, choice, rest))
            for _, width, choice, rest in sorted(feasible, key=lambda x: x[:2])[:5]:
                for order in it.permutations([t for t in groups if rest[t]]):
                    for split in (False, True):
                        self.nfills += 1
                        still = rest.copy()
                        remain, _ = self.stuff(boxes, order, still, split)
                        if any(still.values()):
                            continue
                        x = right.x
                        result = body + extra + remain
                        for t, (used, qty, cols, turn) in zip(groups, choice):
                            w, h = self.cell(t, turn)
                            result.extend(
                                (t, turn, x + (j % cols) * w, (j // cols) * h) for j in range(qty)
                            )
                            x += used
                        return result
        return None

    def solve(self):
        self.clustering()
        self.pairwise_placement()
        best = 0
        chosen = []
        # Tìm nhị phân số bộ thử. Kết quả chỉ là nghiệm khả thi của cách xếp này.
        for order in self.orders:
            low = best
            high = self.upper + 1
            while low + 1 < high:
                n = (low + high) // 2
                trial = self.pack_vertical(n, order)
                if trial:
                    low = best = n
                    chosen = trial
                else:
                    high = n
        layout = []
        for i, a, x, y, num, d, e, step in chosen:
            for j in range(num):
                layout.append((i, (a + step * (j % 2)) % 4, x, y))
                y += d if j % 2 == 0 else e
        # Kiểm tra thêm các mốc cao hơn vì thứ tự và cách chia dải có thể làm đổi kết quả.
        for n in range(self.upper, best, -1):
            if not self.major:
                break
            test = next((arr for plan in self.group_plans(n) if (arr := self.fill_gaps(plan, n))), None)
            if test is not None:
                best = n
                layout = test
                break
        self.method = "Dải hỗn hợp" if best and len(layout) > sum(z[4] for z in chosen) else "Dải dọc"
        used = Counter()
        placed = []
        for i, a, x, y in layout:
            kit = 1 + used[i] // self.qty[i]
            used[i] += 1
            origin = np.round([x, y], 6)
            vertices = np.round(self.forms[i, a] + origin, 6)
            placed.append(
                {"set_id": kit, "piece_id": self.pieces[i]["id"], "vertices": vertices.tolist()}
            )
        placed.sort(key=lambda r: (r["set_id"], r["piece_id"]))
        return best, placed
