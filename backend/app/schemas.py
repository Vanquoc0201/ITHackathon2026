from typing import List, Optional, Tuple
from pydantic import BaseModel, Field

Vertex = Tuple[float, float]


class PieceInput(BaseModel):
    id: str
    quantity: int = Field(..., gt=0)
    vertices: List[Vertex]


class NestingRequest(BaseModel):
    name: Optional[str] = "custom_input.json"
    L: Optional[float] = Field(default=None, gt=0)
    W: Optional[float] = Field(default=None, gt=0)
    sheet_length: Optional[float] = Field(default=6000.0, gt=0)
    sheet_width: Optional[float] = Field(default=1500.0, gt=0)
    min_gap: float = Field(default=1.0, ge=0)
    pieces: List[PieceInput]


class PlacedPiece(BaseModel):
    set_id: int
    piece_id: str
    label: str              # Nhãn A, B, C...
    label_x: float          # Tọa độ X đặt nhãn (từ maximum_inscribed_circle)
    label_y: float          # Tọa độ Y đặt nhãn
    font_size: float        # Cỡ chữ tự co giãn theo độ rộng mảnh
    vertices: List[Vertex]
    color: str


class LegendItem(BaseModel):
    label: str              # A, B, C...
    piece_id: str           # Mã gốc (piece0, piece1...)
    color: str
    qty_per_set: int
    total_qty: int
    thumbnail_points: str   # Points của hình rập thu nhỏ trong SVG 110×34


class Metrics(BaseModel):
    total_sets: int
    total_pieces: int
    utilization_pct: float
    waste_area_m2: float
    min_gap_mm: float
    runtime_ms: float
    violations: int
    method: str


class NestingResponse(BaseModel):
    name: str
    sheet_length: float
    sheet_width: float
    metrics: Metrics
    legend: List[LegendItem]
    placements: List[PlacedPiece]
    svg: str