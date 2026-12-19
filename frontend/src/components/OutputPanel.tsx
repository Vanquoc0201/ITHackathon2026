import { Download } from "lucide-react";
import type { NestingResponse } from "../lib/types";

interface Props {
  result: NestingResponse | null;
}

function downloadFile(content: string, filename: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function OutputPanel({ result }: Props) {
  const jsonOutput = result
    ? JSON.stringify(
        {
          placements: result.placements.map(({ set_id, piece_id, vertices }) => ({
            set_id,
            piece_id,
            vertices,
          })),
        },
        null,
        2
      )
    : "";

  return (
    <aside className="flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-slate-900">JSON đầu ra</h2>
        <div className="flex gap-1.5">
          <button
            disabled={!result}
            onClick={() =>
              result &&
              downloadFile(jsonOutput, `${result.name.replace(".json", "")}_out.json`, "application/json")
            }
            className="flex items-center gap-1 rounded-lg bg-[#0B1120] px-2.5 py-1.5 text-[11px] font-semibold text-white transition hover:bg-slate-800 disabled:opacity-40"
          >
            <Download className="h-3 w-3" />
            JSON
          </button>
          <button
            disabled={!result}
            onClick={() =>
              result &&
              downloadFile(result.svg, `${result.name.replace(".json", "")}.svg`, "image/svg+xml")
            }
            className="flex items-center gap-1 rounded-lg bg-[#00B4F0] px-2.5 py-1.5 text-[11px] font-semibold text-white transition hover:bg-sky-500 disabled:opacity-40"
          >
            <Download className="h-3 w-3" />
            SVG
          </button>
        </div>
      </div>

      <pre className="h-[468px] overflow-auto rounded-xl bg-[#0B1120] p-3 font-mono text-[11px] leading-relaxed text-emerald-300">
        {jsonOutput || '{\n  "placements": []\n}'}
      </pre>
    </aside>
  );
}