import { useState } from "react";
import { TransformWrapper, TransformComponent } from "react-zoom-pan-pinch";
import { ZoomIn, ZoomOut, RotateCcw } from "lucide-react";
import type { NestingResponse, PlacedPiece } from "../lib/types";

interface Props {
  result: NestingResponse | null;
}

export function NestingCanvas({ result }: Props) {
  const [hoveredPiece, setHoveredPiece] = useState<PlacedPiece | null>(null);
  const [activeLabel, setActiveLabel] = useState<string | null>(null);

  return (
    <div className="flex flex-1 flex-col gap-3">
      {/* Khung SVG chính */}
      <div className="relative flex min-h-[380px] flex-1 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <TransformWrapper
          initialScale={1}
          minScale={0.4}
          maxScale={10}
          centerOnInit={true}
          wheel={{ disabled: true }}
          doubleClick={{ disabled: true }}
          pinch={{ disabled: true }}
        >
          {({ zoomIn, zoomOut, resetTransform }) => (
            <>
              <div className="flex items-center justify-between border-b border-slate-200 px-4 py-2">
                <span className="text-xs font-medium text-slate-600">
                  {result
                    ? `Khổ vải: ${result.sheet_length} × ${result.sheet_width} mm · ${result.metrics.method}`
                    : "Chưa có sơ đồ — chọn tệp và nhấn Chạy xếp rập"}
                </span>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => zoomIn()}
                    className="rounded-md border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100"
                    title="Phóng to"
                  >
                    <ZoomIn className="h-3.5 w-3.5" />
                  </button>
                  <button
                    onClick={() => zoomOut()}
                    className="rounded-md border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100"
                    title="Thu nhỏ"
                  >
                    <ZoomOut className="h-3.5 w-3.5" />
                  </button>
                  <button
                    onClick={() => resetTransform()}
                    className="rounded-md border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100"
                    title="Đặt lại"
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>

              <div className="flex flex-1 items-center justify-center overflow-hidden bg-slate-100 p-3">
                {result ? (
                  <TransformComponent
                    wrapperClass="!w-full !h-full"
                    contentClass="!w-full !h-full flex items-center justify-center"
                  >
                    <svg
                      viewBox={`0 0 ${result.sheet_length} ${result.sheet_width}`}
                      preserveAspectRatio="xMidYMid meet"
                      className="max-h-full w-full rounded-lg border border-slate-800 bg-[#102132] shadow-md"
                    >
                      <g transform={`translate(0 ${result.sheet_width}) scale(1 -1)`}>
                        {result.placements.map((p, idx) => {
                          const isSameSet = hoveredPiece?.set_id === p.set_id;
                          const isSameLabel = activeLabel === p.label;
                          const dimmed =
                            (activeLabel && !isSameLabel) ||
                            (hoveredPiece && !isSameSet);

                          return (
                            <g key={`${p.set_id}-${p.piece_id}-${idx}`}>
                              <polygon
                                points={p.vertices.map(([x, y]) => `${x},${y}`).join(" ")}
                                fill={hoveredPiece === p ? "#ffffff" : isSameSet ? "#fff6bd" : p.color}
                                fillOpacity={dimmed ? 0.28 : 1}
                                stroke="#102132"
                                strokeWidth={isSameSet ? 1.5 : 0.9}
                                onMouseEnter={() => setHoveredPiece(p)}
                                onMouseLeave={() => setHoveredPiece(null)}
                                className="cursor-pointer transition-opacity duration-150"
                              />
                              <text
                                transform={`translate(${p.label_x} ${p.label_y}) scale(1 -1)`}
                                textAnchor="middle"
                                dy="0.35em"
                                fontFamily="Arial, sans-serif"
                                fontSize={p.font_size}
                                fontWeight="bold"
                                fill="#102132"
                                opacity={dimmed ? 0.2 : 1}
                                className="pointer-events-none select-none"
                              >
                                {p.label}
                              </text>
                            </g>
                          );
                        })}
                      </g>
                    </svg>
                  </TransformComponent>
                ) : (
                  <p className="text-sm text-slate-400">
                    Sơ đồ SVG sẽ hiển thị tại đây sau khi chạy thuật toán.
                  </p>
                )}
              </div>
            </>
          )}
        </TransformWrapper>

        {hoveredPiece && (
          <div className="pointer-events-none absolute bottom-3 left-3 rounded-lg bg-[#0B1120]/95 px-3 py-1.5 text-xs text-white shadow-lg">
            <span className="font-bold text-[#00B4F0]">
              {hoveredPiece.label} ({hoveredPiece.piece_id})
            </span>{" "}
            · Bộ {hoveredPiece.set_id} · {hoveredPiece.vertices.length} đỉnh
          </div>
        )}
      </div>

      {/* Bảng chú giải (Legend) */}
      {result && result.legend.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="mb-2 flex items-center justify-between">
            <h3 className="text-xs font-bold text-slate-900">
              Chú giải · {result.legend.length} loại rập
            </h3>
            <span className="text-[11px] text-slate-400">
              Rê chuột vào một loại để làm nổi bật trên sơ đồ
            </span>
          </div>

          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            {result.legend.map((item) => (
              <div
                key={item.label}
                onMouseEnter={() => setActiveLabel(item.label)}
                onMouseLeave={() => setActiveLabel(null)}
                className={`flex cursor-pointer items-center justify-between rounded-xl border px-3 py-2 text-xs transition ${
                  activeLabel === item.label
                    ? "border-[#00B4F0] bg-sky-50"
                    : "border-slate-100 bg-slate-50 hover:bg-slate-100"
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <span
                    className="flex h-7 w-7 items-center justify-center rounded-md text-xs font-bold text-[#102132]"
                    style={{ backgroundColor: item.color }}
                  >
                    {item.label}
                  </span>
                  <span className="font-medium text-slate-800">{item.piece_id}</span>
                </div>

                <svg width="78" height="24" viewBox="0 0 110 34" className="mx-2">
                  <polygon
                    points={item.thumbnail_points}
                    fill={item.color}
                    stroke="#102132"
                    strokeWidth="1"
                  />
                </svg>

                <div className="flex items-center gap-3 text-[11px] text-slate-600">
                  <span>{item.qty_per_set}/bộ</span>
                  <span className="font-bold text-slate-900">{item.total_qty}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}