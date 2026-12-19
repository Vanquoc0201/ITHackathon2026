import { Cpu } from "lucide-react";

export function Header() {
  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-800 bg-[#0B1120] px-6 text-white">
      <div className="flex items-center gap-3">
        <img
          src="/dreamlab-logo.png"
          alt="DreamLab"
          className="h-9 w-9 rounded-lg bg-white object-contain p-0.5"
          onError={(e) => {
            (e.currentTarget as HTMLImageElement).style.display = "none";
          }}
        />
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-bold tracking-tight">
              DREAM <span className="text-[#00B4F0]">Lab</span>
            </h1>
            <span className="rounded-full bg-[#00B4F0]/15 px-2.5 py-0.5 text-[11px] font-medium text-[#00B4F0]">
              Nesting Studio
            </span>
          </div>
          <p className="text-xs text-slate-400">
            CPBLG-Nest – A Hybrid Heuristic for 2D Garment Nesting Optimization · IT Hackathon 2026
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-300">
        <Cpu className="h-3.5 w-3.5 text-[#00B4F0]" />
        <span>Engine: Python · NumPy · Shapely</span>
      </div>
    </header>
  );
}