import type { Metrics } from "../lib/types";

interface Props {
  metrics: Metrics | null;
}

export function MetricsBar({ metrics }: Props) {
  const items = [
    {
      label: "Số bộ (n)",
      value: metrics ? metrics.total_sets : "—",
      color: metrics ? "text-[#00B4F0]" : "text-slate-900",
    },
    { label: "Tổng mảnh", value: metrics ? metrics.total_pieces : "—" },
    {
      label: "Độ phủ",
      value: metrics ? `${metrics.utilization_pct}%` : "—",
      color: metrics ? "text-[#00B4F0]" : "text-slate-900",
    },
    { label: "Vải thừa", value: metrics ? `${metrics.waste_area_m2} m²` : "—" },
    { label: "Khe min", value: metrics ? `${metrics.min_gap_mm} mm` : "—" },
    { label: "Thời gian", value: metrics ? `${(metrics.runtime_ms / 1000).toFixed(3)} s` : "—" },
    {
      label: "Vi phạm",
      value: metrics ? metrics.violations : "—",
      color: metrics
        ? metrics.violations === 0
          ? "text-emerald-600"
          : "text-red-600"
        : "text-slate-900",
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-7">
      {items.map((item) => (
        <div
          key={item.label}
          className="rounded-xl border border-slate-200 bg-white px-3 py-2 shadow-sm"
        >
          <p className="text-[11px] font-medium text-slate-500">{item.label}</p>
          <p
            className={`mt-0.5 text-sm font-bold ${item.color ?? "text-slate-900"}`}
          >
            {item.value}
          </p>
        </div>
      ))}
    </div>
  );
}