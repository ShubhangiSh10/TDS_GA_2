from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import numpy as np

# Load telemetry data from JSON file
import json

with open('q-vercel-latency.json', 'r') as f:
    telemetry = json.load(f)

app = FastAPI()

# Enable CORS for POST requests from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

class QueryPayload(BaseModel):
    regions: List[str]
    threshold_ms: float

@app.post("/")
async def latency_metrics(payload: QueryPayload):
    regions = payload.regions
    threshold = payload.threshold_ms

    # Filter telemetry data by requested regions
    filtered = [d for d in telemetry if d["region"] in regions]

    # Group data by region
    region_data = {}
    for d in filtered:
        region = d["region"]
        region_data.setdefault(region, []).append(d)

    # Compute metrics per region
    result = {}
    for region, records in region_data.items():
        latencies = [r["latency_ms"] for r in records]
        uptimes = [r["uptime_pct"] for r in records]
        breaches = sum(1 for l in latencies if l > threshold)

        avg_latency = float(np.mean(latencies)) if latencies else 0.0
        p95_latency = float(np.percentile(latencies, 95)) if latencies else 0.0
        avg_uptime = float(np.mean(uptimes)) if uptimes else 0.0

        result[region] = {
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 2),
            "breaches": breaches
        }

    return result
