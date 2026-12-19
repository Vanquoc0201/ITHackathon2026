export type Vertex = [number, number];

export interface PieceInput {
  id: string;
  quantity: number;
  vertices: Vertex[];
}

export interface NestingRequest {
  name?: string;
  L?: number;
  W?: number;
  sheet_length?: number;
  sheet_width?: number;
  min_gap?: number;
  pieces: PieceInput[];
}

export interface PlacedPiece {
  set_id: number;
  piece_id: string;
  label: string;
  label_x: number;
  label_y: number;
  font_size: number;
  vertices: Vertex[];
  color: string;
}

export interface LegendItem {
  label: string;
  piece_id: string;
  color: string;
  qty_per_set: number;
  total_qty: number;
  thumbnail_points: string;
}

export interface Metrics {
  total_sets: number;
  total_pieces: number;
  utilization_pct: number;
  waste_area_m2: number;
  min_gap_mm: number;
  runtime_ms: number;
  violations: number;
  method: string;
}

export interface NestingResponse {
  name: string;
  sheet_length: number;
  sheet_width: number;
  metrics: Metrics;
  legend: LegendItem[];
  placements: PlacedPiece[];
  svg: string;
}