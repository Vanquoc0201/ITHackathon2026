import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import NestingRequest, NestingResponse
from app.services.solver_adapter import run_nesting

app = FastAPI(title="DreamLabs Nesting Studio API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Khi deploy production, đổi thành domain Vercel của nhóm
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"


@app.get("/api/health")
def health():
    return {"status": "ok", "team": "DreamLabs"}


@app.get("/api/samples")
def list_samples():
    if not SAMPLES_DIR.exists():
        return {"samples": []}
    return {"samples": sorted(p.name for p in SAMPLES_DIR.glob("*.json"))}


@app.get("/api/samples/{filename}")
def get_sample(filename: str):
    path = (SAMPLES_DIR / filename).resolve()
    if not path.is_file() or path.parent != SAMPLES_DIR.resolve():
        raise HTTPException(status_code=404, detail="Sample not found")
    return json.loads(path.read_text(encoding="utf-8"))


@app.post("/api/solve", response_model=NestingResponse)
def solve(req: NestingRequest):
    return run_nesting(req)