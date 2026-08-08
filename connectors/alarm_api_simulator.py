from fastapi import FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
import datetime
from connectors.cmms_db import init_cmms_db, query_work_orders

app = FastAPI(
    title="Alarm Management API Simulator",
    description="Postman-compliant API simulator handling alarms, trends, flood analysis, calculations, and CMMS integration.",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    init_cmms_db()

# --- Request / Response Models ---

class TimeRange(BaseModel):
    start_time: str
    end_time: str

class SummaryRequest(BaseModel):
    asset_ids: Optional[List[str]] = None
    site: Optional[str] = None
    unit: Optional[str] = None
    time_range: TimeRange
    severity: Optional[List[str]] = None
    alarm_types: Optional[List[str]] = None
    group_by: Optional[List[str]] = None
    kpis: Optional[List[str]] = None

class TrendsRequest(BaseModel):
    asset_ids: Optional[List[str]] = None
    site: Optional[str] = None
    time_range: TimeRange
    bucket: Optional[str] = "daily"
    metrics: Optional[List[str]] = None

class CorrelationRequest(BaseModel):
    asset_ids: List[str]
    time_range: TimeRange
    correlation_method: Optional[str] = "cooccurrence"
    lag_window_minutes: Optional[int] = 15
    severity_threshold: Optional[str] = "medium"
    min_support: Optional[int] = 1

class FloodAnalysisRequest(BaseModel):
    unit: str
    time_range: TimeRange
    threshold_count: Optional[int] = 10
    rolling_window_minutes: Optional[int] = 10

class RationalizationRequest(BaseModel):
    asset_ids: Optional[List[str]] = None
    site: Optional[str] = None
    unit: Optional[str] = None
    time_range: TimeRange
    recurrence_threshold: Optional[int] = 5
    stale_minutes_threshold: Optional[int] = 180

class PriorityScoreRequest(BaseModel):
    alarm_id: str

class RecommendationRequest(BaseModel):
    alarm_id: str
    include_related: Optional[bool] = True
    include_asset_context: Optional[bool] = True
    include_historical_pattern: Optional[bool] = True

class CalculationGenerateRequest(BaseModel):
    calculation_type: str
    filters: Dict[str, Any]

class CalculationExecuteRequest(BaseModel):
    calculation_id: str
    filters: Dict[str, Any]

# --- Helper Trace Collector ---
def extract_headers(trace_id: Optional[str], x_client_id: Optional[str], x_metadata_tag: Optional[str]) -> Dict[str, str]:
    return {
        "trace_id": trace_id or f"trace-{uuid.uuid4().hex[:8]}",
        "x_client_id": x_client_id or "default-client",
        "x_metadata_tag": x_metadata_tag or "general"
    }

# --- Endpoints matching Postman Spec ---

@app.get("/health", tags=["00 - Health"])
def health():
    return {"status": "ok", "service": "Alarm API Simulator"}

@app.get("/assets/search", tags=["01 - Search Asset"])
def search_assets(
    query: str = Query(...),
    limit: int = Query(10),
    unit: Optional[str] = Query(None)
):
    """Postman expects response JSON containing `results: [{ asset_id: ... }]`"""
    results = [
        {"asset_id": "BFP-101", "name": "Boiler Feed Pump 101", "type": "Pump", "unit": "Unit 1", "site": "NorthPlant"},
        {"asset_id": "BFP-102", "name": "Boiler Feed Pump 102", "type": "Pump", "unit": "Unit 1", "site": "NorthPlant"},
        {"asset_id": "CMP-301", "name": "Motor Compressor 301", "type": "Compressor/Motor", "unit": "Unit 5", "site": "SouthPlant"}
    ]
    
    filtered = [r for r in results if query.lower() in r["name"].lower() or query.lower() in r["type"].lower() or query.lower() in r["asset_id"].lower()]
    if not filtered:
        filtered = [{"asset_id": f"AST-{uuid.uuid4().hex[:4].upper()}", "name": query, "type": "Generic Asset", "unit": unit or "Unit 1", "site": "NorthPlant"}]
    
    return {"results": filtered[:limit]}

@app.get("/assets/{asset_id}/metadata", tags=["02 - Asset Metadata"])
def get_asset_metadata(asset_id: str):
    return {
        "asset_id": asset_id,
        "name": f"Asset {asset_id}",
        "criticality": "HIGH" if "101" in asset_id else "MEDIUM",
        "manufacturer": "ABB Industrial Systems",
        "install_date": "2020-03-15"
    }

@app.get("/alarms", tags=["03 - Get Alarms"])
def get_alarms(
    asset_id: Optional[str] = Query(None),
    site: Optional[str] = Query(None),
    unit: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1),
    page_size: int = Query(50),
    sort_by: str = Query("start_time"),
    sort_order: str = Query("desc")
):
    """Postman expects response JSON containing `data: [{ alarm_id: ... }]`"""
    alarms = [
        {
            "alarm_id": "ALM-8001",
            "asset_id": asset_id or "BFP-101",
            "alarm_name": "HIGH_VIBRATION",
            "severity": "CRITICAL",
            "status": status or "active",
            "start_time": "2026-06-10T14:22:00Z",
            "value": 8.4,
            "unit": "mm/s"
        },
        {
            "alarm_id": "ALM-8002",
            "asset_id": asset_id or "BFP-101",
            "alarm_name": "BEARING_TEMP_HIGH",
            "severity": "HIGH",
            "status": status or "acknowledged",
            "start_time": "2026-06-12T09:15:00Z",
            "value": 89.2,
            "unit": "degC"
        }
    ]
    return {
        "total": len(alarms),
        "page": page,
        "page_size": page_size,
        "data": alarms
    }

@app.get("/alarms/{alarm_id}", tags=["04 - Get Alarm by ID"])
def get_alarm_by_id(alarm_id: str):
    return {
        "alarm_id": alarm_id,
        "asset_id": "BFP-101",
        "alarm_name": "HIGH_VIBRATION",
        "severity": "CRITICAL",
        "status": "active",
        "start_time": "2026-06-10T14:22:00Z",
        "description": "Drive end bearing radial vibration threshold exceeded"
    }

@app.post("/alarms/summary", tags=["05 - Alarm Summary"])
def alarm_summary(
    req: SummaryRequest,
    trace_id: Optional[str] = Header(None),
    x_client_id: Optional[str] = Header(None, alias="x-client-id"),
    x_metadata_tag: Optional[str] = Header(None, alias="x-metadata-tag")
):
    meta = extract_headers(trace_id, x_client_id, x_metadata_tag)
    return {
        "summary": {
            "total_alarms": 24,
            "critical_alarms": 10,
            "high_alarms": 14,
            "recurring_rate": 0.42,
            "avg_ack_delay_seconds": 185
        },
        "groups": [
            {"group_key": "HIGH_VIBRATION", "alarm_count": 14},
            {"group_key": "BEARING_TEMP_HIGH", "alarm_count": 10}
        ],
        "trace_metadata": meta
    }

@app.post("/alarms/trends", tags=["06 - Alarm Trends"])
def alarm_trends(req: TrendsRequest):
    return {
        "bucket": req.bucket,
        "time_series": [
            {"timestamp": "2026-05-01T00:00:00Z", "alarm_count": 3, "avg_ack_delay": 120},
            {"timestamp": "2026-05-02T00:00:00Z", "alarm_count": 8, "avg_ack_delay": 210},
            {"timestamp": "2026-05-03T00:00:00Z", "alarm_count": 13, "avg_ack_delay": 340}
        ]
    }

@app.post("/alarms/correlation", tags=["07 - Alarm Correlation"])
def alarm_correlation(
    req: CorrelationRequest,
    trace_id: Optional[str] = Header(None),
    x_client_id: Optional[str] = Header(None, alias="x-client-id"),
    x_metadata_tag: Optional[str] = Header(None, alias="x-metadata-tag")
):
    meta = extract_headers(trace_id, x_client_id, x_metadata_tag)
    return {
        "correlations": [
            {
                "asset_pair": [req.asset_ids[0], req.asset_ids[1] if len(req.asset_ids) > 1 else "HEX-301"],
                "correlation_score": 0.89,
                "cooccurring_events": 12,
                "primary_cause": "BEARING_TEMP_HIGH -> HIGH_VIBRATION"
            }
        ],
        "trace_metadata": meta
    }

@app.post("/alarms/flood-analysis", tags=["08 - Flood Analysis"])
def flood_analysis(req: FloodAnalysisRequest):
    return {
        "unit": req.unit,
        "flood_detected": True,
        "flood_windows": [
            {"start": "2026-06-01T10:00:00Z", "end": "2026-06-01T10:10:00Z", "alarm_count": 28}
        ]
    }

@app.post("/alarms/rationalization-candidates", tags=["09 - Rationalization Candidates"])
def rationalization_candidates(req: RationalizationRequest):
    return {
        "candidates": [
            {
                "alarm_name": "HIGH_VIBRATION",
                "asset_id": req.asset_ids[0] if req.asset_ids else "BFP-101",
                "recurrence_count": 18,
                "recommendation": "Adjust deadband threshold by +5% or implement 10-second delay timer"
            }
        ]
    }

@app.post("/alarms/priority-score", tags=["10 - Priority Score"])
def priority_score(req: PriorityScoreRequest):
    return {
        "alarm_id": req.alarm_id,
        "priority_score": 88.5,
        "urgency": "CRITICAL",
        "impact_factors": ["High Criticality Asset", "Safety Interlock Hazard", "Sustained > 15 mins"]
    }

@app.post("/recommendations/operator-actions", tags=["11 - Operator Recommendations"])
def operator_recommendations(
    req: RecommendationRequest,
    trace_id: Optional[str] = Header(None),
    x_client_id: Optional[str] = Header(None, alias="x-client-id"),
    x_metadata_tag: Optional[str] = Header(None, alias="x-metadata-tag")
):
    meta = extract_headers(trace_id, x_client_id, x_metadata_tag)
    return {
        "alarm_id": req.alarm_id,
        "recommendations": [
            "Check lubricating oil pressure and filter differential.",
            "Verify drive shaft alignment using laser alignment tool.",
            "Inspect mechanical seal flushing fluid temperature."
        ],
        "trace_metadata": meta
    }

@app.post("/calculation-code/generate", tags=["12 - Generate Calculation Code"])
def generate_calculation_code(req: CalculationGenerateRequest):
    calc_id = f"calc-{uuid.uuid4().hex[:8]}"
    return {
        "calculation_id": calc_id,
        "calculation_type": req.calculation_type,
        "status": "GENERATED",
        "generated_code_snippet": f"def calculate_{req.calculation_type}(data): return data.count() * 1.5"
    }

@app.post("/calculation-code/execute", tags=["13 - Execute Calculation Code"])
def execute_calculation_code(
    req: CalculationExecuteRequest,
    trace_id: Optional[str] = Header(None),
    x_client_id: Optional[str] = Header(None, alias="x-client-id"),
    x_metadata_tag: Optional[str] = Header(None, alias="x-metadata-tag")
):
    meta = extract_headers(trace_id, x_client_id, x_metadata_tag)
    return {
        "calculation_id": req.calculation_id,
        "execution_status": "SUCCESS",
        "result_value": 42.85,
        "unit": "KPI_INDEX",
        "trace_metadata": meta
    }

@app.get("/analytics/kpi-definitions", tags=["14 - KPI Definitions"])
def kpi_definitions():
    return {
        "kpis": [
            {"name": "alarm_count", "description": "Total count of active and historical alarm occurrences"},
            {"name": "recurring_rate", "description": "Percentage of alarms repeating within rolling 24-hour window"},
            {"name": "avg_ack_delay", "description": "Average time elapsed before operator acknowledgment"}
        ]
    }

@app.get("/api/v1/cmms/work_orders", tags=["CMMS Integration"])
def get_cmms_orders(asset_id: Optional[str] = Query(None), status: Optional[str] = Query(None)):
    orders = query_work_orders(asset_id=asset_id, status=status)
    return {"total_count": len(orders), "work_orders": orders}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("connectors.alarm_api_simulator:app", host="0.0.0.0", port=8000, reload=True)