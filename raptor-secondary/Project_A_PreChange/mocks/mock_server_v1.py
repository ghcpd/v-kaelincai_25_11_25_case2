import json
import os
import time
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="Mock V1 CheckStock")

CONFIG_PATH = os.getenv("TEST_DATA_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "test_data.json"))

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    TEST_CASES = {case["id"]: case for case in json.load(f)}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/checkStock")
async def check_stock(request: Request):
    case_id = request.headers.get("X-Test-Case") or request.query_params.get("case_id")
    if not case_id:
        raise HTTPException(status_code=400, detail="Missing X-Test-Case header")

    case = TEST_CASES.get(case_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Unknown case_id {case_id}")

    mock_v1 = case.get("mock_v1", {})
    latency_ms = mock_v1.get("latency_ms", 0) or 0
    response_spec = mock_v1.get("response", {"status": 500, "body": {"error": "no_response_configured"}})

    # Simulate latency
    if latency_ms > 0:
        await _sleep_ms(latency_ms)

    return JSONResponse(status_code=response_spec.get("status", 200), content=response_spec.get("body", {}))


async def _sleep_ms(ms: float):
    # non-blocking sleep
    await request_sleep(ms / 1000.0)


async def request_sleep(seconds: float):
    # FastAPI/Starlette compatible sleep
    import asyncio

    await asyncio.sleep(seconds)


if __name__ == "__main__":
    port = int(os.getenv("V1_PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
