import httpx
import os
from typing import Dict, Any, Optional
from mcp_servers.alarm_management.schemas.mcp_schemas import (
    AssetSearchInput, AlarmRetrievalInput, AlarmSummaryInput, CorrelationInput, CMMSWorkOrdersInput
)

BACKEND_URL = os.getenv("ALARM_API_BASE_URL", "http://localhost:8000")
TIMEOUT_SECONDS = 5.0

def get_trace_headers(trace_id: Optional[str] = None) -> Dict[str, str]:
    return {
        "trace_id": trace_id or "trace-mcp-001",
        "x-client-id": "mcp-copilot-client",
        "x-metadata-tag": "mcp-execution"
    }

async def execute_search_assets(input_data: AssetSearchInput) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        try:
            res = await client.get(f"{BACKEND_URL}/assets/search", params={"query": input_data.query, "limit": input_data.limit})
            res.raise_for_status()
            return res.json()
        except httpx.HTTPError as e:
            return {"error": f"Failed to search assets: {str(e)}", "status": "ERROR"}

async def execute_get_alarms(input_data: AlarmRetrievalInput) -> Dict[str, Any]:
    params = {"asset_id": input_data.asset_id, "page_size": input_data.page_size}
    if input_data.status:
        params["status"] = input_data.status
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        try:
            res = await client.get(f"{BACKEND_URL}/alarms", params=params)
            res.raise_for_status()
            return res.json()
        except httpx.HTTPError as e:
            return {"error": f"Failed to retrieve alarms: {str(e)}", "status": "ERROR"}

async def execute_get_alarm_summary(input_data: AlarmSummaryInput) -> Dict[str, Any]:
    payload = {
        "asset_ids": input_data.asset_ids,
        "time_range": {"start_time": input_data.start_time, "end_time": input_data.end_time},
        "severity": ["high", "critical"],
        "kpis": ["alarm_count", "recurring_rate"]
    }
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        try:
            res = await client.post(f"{BACKEND_URL}/alarms/summary", json=payload, headers=get_trace_headers())
            res.raise_for_status()
            return res.json()
        except httpx.HTTPError as e:
            return {"error": f"Failed to calculate alarm summary: {str(e)}", "status": "ERROR"}

async def execute_get_correlation(input_data: CorrelationInput) -> Dict[str, Any]:
    payload = {
        "asset_ids": input_data.asset_ids,
        "time_range": {"start_time": "2026-05-01T00:00:00Z", "end_time": "2026-07-01T00:00:00Z"},
        "correlation_method": input_data.correlation_method
    }
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        try:
            res = await client.post(f"{BACKEND_URL}/alarms/correlation", json=payload, headers=get_trace_headers())
            res.raise_for_status()
            return res.json()
        except httpx.HTTPError as e:
            return {"error": f"Failed to calculate correlations: {str(e)}", "status": "ERROR"}

async def execute_get_work_orders(input_data: CMMSWorkOrdersInput) -> Dict[str, Any]:
    params = {}
    if input_data.asset_id:
        params["asset_id"] = input_data.asset_id
    if input_data.status:
        params["status"] = input_data.status
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        try:
            res = await client.get(f"{BACKEND_URL}/api/v1/cmms/work_orders", params=params)
            res.raise_for_status()
            return res.json()
        except httpx.HTTPError as e:
            return {"error": f"Failed to query CMMS work orders: {str(e)}", "status": "ERROR"}