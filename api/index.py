from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import numpy as np
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

data_path = Path(__file__).parent / "q-vercel-latency.json"
with open(data_path) as f:
    telemetry = json.load(f)

class Request(BaseModel):
    regions: list[str]
    threshold_ms: float

@app.post("/api")
def analyze(req: Request):
    result = {}
    for region in req.regions:
        records = [r for r in telemetry if r["region"] == region]
        latencies = [r["latency_ms"] for r in records]
        uptimes = [r["uptime"] for r in records]
        result[region] = {
            "avg_latency": round(float(np.mean(latencies)), 2),
            "p95_latency": round(float(np.percentile(latencies, 95)), 2),
            "avg_uptime":  round(float(np.mean(uptimes)), 2),
            "breaches":    int(sum(1 for l in latencies if l > req.threshold_ms))
        }
    return result
