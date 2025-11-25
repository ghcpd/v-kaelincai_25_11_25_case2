import json
import os
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import uvicorn
import asyncio

app = FastAPI(title="Mock V2 Stock Availability")

CONFIG_PATH = os.getenv("TEST_DATA_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "test_data.json"))
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    TEST_CASES = {case["id"]: case for case in json.load(f)}

CALL_COUNTS: Dict[str, int] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v2/stock/availability")
async def stock_availability(request: Request):
    case_id = request.headers.get("X-Test-Case") or request.query_params.get("case_id")
    if not case_id:
        raise HTTPException(status_code=400, detail="Missing X-Test-Case header")

    case = TEST_CASES.get(case_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Unknown case_id {case_id}")

    mock_v2 = case.get("mock_v2", {})
    responses = mock_v2.get("responses", [])
    if not responses:
        responses = [{"status": 500, "body": {"error": "no_response_configured"}}]

    count = CALL_COUNTS.get(case_id, 0)
    CALL_COUNTS[case_id] = count + 1

    idx = min(count, len(responses) - 1)
    response_spec = responses[idx]
    latency_ms = response_spec.get("latency_ms", 0) or 0

    if latency_ms > 0:
        await asyncio.sleep(latency_ms / 1000.0)

    return JSONResponse(status_code=response_spec.get("status", 200), content=response_spec.get("body", {}))


if __name__ == "__main__":
    port = int(os.getenv("V2_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
