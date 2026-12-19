import { useEffect, useState } from "react";
import { Header } from "./components/Header";
import { InputPanel } from "./components/InputPanel";
import { MetricsBar } from "./components/MetricsBar";
import { NestingCanvas } from "./components/NestingCanvas";
import { OutputPanel } from "./components/OutputPanel";
import { fetchSampleData, fetchSamples, solveNesting } from "./lib/api";
import type { NestingRequest, NestingResponse } from "./lib/types";

export default function App() {
  const [samples, setSamples] = useState<string[]>([]);
  const [selectedSample, setSelectedSample] = useState("");
  const [payload, setPayload] = useState<NestingRequest | null>(null);
  const [jsonText, setJsonText] = useState("");
  const [result, setResult] = useState<NestingResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchSamples()
      .then(setSamples)
      .catch(() => setSamples([]));
  }, []);

  const handleSelectSample = async (name: string) => {
    setSelectedSample(name);
    setError("");
    if (!name) return;
    const data = await fetchSampleData(name);
    setPayload({ ...data, name });
    setJsonText(JSON.stringify(data, null, 2));
  };

  const handleUploadFile = async (file: File) => {
    setError("");
    const text = await file.text();
    try {
      const parsed = JSON.parse(text) as NestingRequest;
      setSelectedSample("");
      setPayload({ ...parsed, name: file.name });
      setJsonText(JSON.stringify(parsed, null, 2));
    } catch {
      setError("Tệp JSON không hợp lệ.");
    }
  };

  const handleRun = async () => {
    if (!payload) return;
    setLoading(true);
    setError("");
    try {
      const res = await solveNesting(payload);
      setResult(res);
    } catch {
      setError("Không gọi được API backend. Hãy kiểm tra server FastAPI.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F8FAFC] text-slate-900">
      <Header />

      <main className="mx-auto flex w-full max-w-[1600px] flex-1 flex-col gap-4 p-4">
        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-xs font-medium text-red-700">
            {error}
          </div>
        )}

        <div className="grid flex-1 grid-cols-1 gap-4 lg:grid-cols-[260px_1fr_260px]">
          <InputPanel
            samples={samples}
            selectedSample={selectedSample}
            jsonText={jsonText}
            loading={loading}
            onSelectSample={handleSelectSample}
            onUploadFile={handleUploadFile}
            onRun={handleRun}
          />

          <section className="flex flex-col gap-3">
            <MetricsBar metrics={result?.metrics ?? null} />
            <NestingCanvas result={result} />
          </section>

          <OutputPanel result={result} />
        </div>
      </main>
    </div>
  );
}