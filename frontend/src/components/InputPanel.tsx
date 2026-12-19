import { Play, Upload } from "lucide-react";
import type { ChangeEvent } from "react";

interface Props {
  samples: string[];
  selectedSample: string;
  jsonText: string;
  loading: boolean;
  onSelectSample: (name: string) => void;
  onUploadFile: (file: File) => void;
  onRun: () => void;
}

export function InputPanel({
  samples,
  selectedSample,
  jsonText,
  loading,
  onSelectSample,
  onUploadFile,
  onRun,
}: Props) {
  const handleFile = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) onUploadFile(file);
    e.target.value = "";
  };

  return (
    <aside className="flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-slate-900">JSON đầu vào</h2>
        <span className="rounded-md bg-sky-50 px-2 py-0.5 text-[11px] font-semibold text-[#00B4F0]">
          Input
        </span>
      </div>

      <select
        value={selectedSample}
        onChange={(e) => onSelectSample(e.target.value)}
        className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-[#00B4F0]"
      >
        <option value="">— Chọn tệp mẫu —</option>
        {samples.map((s) => (
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>

      <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-dashed border-[#00B4F0] bg-sky-50/50 px-3 py-2 text-xs font-semibold text-[#00B4F0] transition hover:bg-sky-50">
        <Upload className="h-3.5 w-3.5" />
        <span>Tải tệp .json lên</span>
        <input type="file" accept=".json" onChange={handleFile} className="hidden" />
      </label>

      <pre className="h-[360px] overflow-auto rounded-xl bg-[#0B1120] p-3 font-mono text-[11px] leading-relaxed text-sky-100">
        {jsonText || "// Chọn tệp mẫu hoặc tải tệp .json để xem trước"}
      </pre>

      <button
        onClick={onRun}
        disabled={loading || !jsonText}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#00B4F0] px-4 py-2.5 text-sm font-bold text-white shadow-sm transition hover:bg-sky-500 disabled:cursor-not-allowed disabled:opacity-50"
      >
        <Play className="h-4 w-4 fill-white" />
        {loading ? "Đang chạy thuật toán..." : "Chạy xếp rập"}
      </button>
    </aside>
  );
}