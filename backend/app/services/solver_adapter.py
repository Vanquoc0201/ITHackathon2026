import time
from typing import Dict, List
from shapely.geometry import Polygon
from shapely import maximum_inscribed_circle
from app.schemas import (
    LegendItem,
    Metrics,
    NestingRequest,
    NestingResponse,
    PlacedPiece,
)
from app.services.thuat_toan import Solver
from app.services.kiem_tra import validate

# Bảng màu đồng bộ từ luu_ket_qua.py
PALETTE = [
    "#55cfb2", "#77b2f8", "#ffb256", "#d8a7ff",
    "#f27b78", "#efe780", "#7fd9f5", "#88a3ff",
    "#f694bf", "#a6d27c", "#c3b5f4", "#ffc3a2",
    "#41abb8", "#e8d8b7", "#cdbe62", "#d59870",
]


def _make_thumbnail_points(vertices: List, width: float = 110.0, height: float = 34.0) -> str:
    xs, ys = zip(*vertices)
    cx = (min(xs) + max(xs)) / 2
    cy = (min(ys) + max(ys)) / 2
    dx = max(max(xs) - min(xs), 1e-6)
    dy = max(max(ys) - min(ys), 1e-6)
    scale = min(width / dx, height / dy)
    return " ".join(
        f"{(width / 2) + (u - cx) * scale:.2f},{(height / 2) - (v - cy) * scale:.2f}"
        for u, v in vertices
    )


def _build_svg(length: float, width: float, placements: List[PlacedPiece]) -> str:
    items = []
    for p in placements:
        pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in p.vertices)
        items.append(
            f'<polygon points="{pts}" fill="{p.color}" stroke="#102132" stroke-width="0.9" />'
            f'<text transform="translate({p.label_x:.2f} {p.label_y:.2f}) scale(1 -1)" '
            f'text-anchor="middle" dy="0.35em" font-family="Arial, sans-serif" '
            f'font-size="{p.font_size:.2f}" font-weight="bold" fill="#102132">{p.label}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {length} {width}" '
        f'width="100%" height="100%" preserveAspectRatio="xMidYMid meet">'
        f'<rect x="0" y="0" width="{length}" height="{width}" fill="#102132" />'
        f'<g transform="translate(0 {width}) scale(1 -1)">'
        + "".join(items)
        + "</g></svg>"
    )


def run_nesting(req: NestingRequest) -> NestingResponse:
    L = float(req.L if req.L is not None else req.sheet_length or 6000.0)
    W = float(req.W if req.W is not None else req.sheet_width or 1500.0)

    data = {
        "L": L,
        "W": W,
        "pieces": [p.model_dump() for p in req.pieces],
    }

    t0 = time.perf_counter()
    solver = Solver(data)
    total_sets, raw_placed = solver.solve()
    runtime_ms = (time.perf_counter() - t0) * 1000.0

    # Kiểm tra tính hợp lệ thực tế bằng kiem_tra.py
    violations = 0
    min_gap_mm = 0.0
    if total_sets > 0:
        try:
            checked_sets, gap = validate(data, raw_placed)
            if checked_sets != total_sets or len(raw_placed) != total_sets * sum(solver.qty):
                violations = 1
            min_gap_mm = round(float(gap), 3) if gap is not None else 0.0
        except ValueError:
            violations = 1
            min_gap_mm = 0.0

    # Ánh xạ mã gốc -> nhãn A, B, C... và màu sắc
    id_to_meta: Dict[str, Dict] = {}
    legend: List[LegendItem] = []
    for idx, p in enumerate(data["pieces"]):
        label = chr(65 + idx) if idx < 26 else f"P{idx + 1}"
        color = PALETTE[idx % len(PALETTE)]
        id_to_meta[p["id"]] = {"label": label, "color": color}
        legend.append(
            LegendItem(
                label=label,
                piece_id=p["id"],
                color=color,
                qty_per_set=p["quantity"],
                total_qty=p["quantity"] * total_sets,
                thumbnail_points=_make_thumbnail_points(p["vertices"]),
            )
        )

    placements: List[PlacedPiece] = []
    for r in raw_placed:
        meta = id_to_meta[r["piece_id"]]
        label = meta["label"]
        poly = Polygon(r["vertices"])
        tron = maximum_inscribed_circle(poly)
        lx, ly = tron.coords[0]
        font_size = min(56.0, 1.4 * tron.length / max(len(label), 1))
        placements.append(
            PlacedPiece(
                set_id=r["set_id"],
                piece_id=r["piece_id"],
                label=label,
                label_x=round(float(lx), 3),
                label_y=round(float(ly), 3),
                font_size=round(float(font_size), 2),
                vertices=r["vertices"],
                color=meta["color"],
            )
        )

    sheet_area = L * W
    used_area = total_sets * solver.area_kit
    utilization_pct = (used_area / sheet_area) * 100.0 if sheet_area > 0 else 0.0
    waste_area_m2 = max(0.0, (sheet_area - used_area) / 1_000_000.0)

    metrics = Metrics(
        total_sets=total_sets,
        total_pieces=len(placements),
        utilization_pct=round(utilization_pct, 2),
        waste_area_m2=round(waste_area_m2, 3),
        min_gap_mm=min_gap_mm,
        runtime_ms=round(runtime_ms, 2),
        violations=violations,
        method=getattr(solver, "method", "Dải dọc"),
    )

    return NestingResponse(
        name=req.name or "custom_input.json",
        sheet_length=L,
        sheet_width=W,
        metrics=metrics,
        legend=legend,
        placements=placements,
        svg=_build_svg(L, W, placements),
    )