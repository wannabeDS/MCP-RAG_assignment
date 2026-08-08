from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class AssetSearchInput(BaseModel):
    query: str = Field(..., description="Asset identifier or name, e.g., 'Boiler Feed Pump 101'")
    limit: int = Field(default=10, description="Maximum number of assets to return")

class AlarmRetrievalInput(BaseModel):
    asset_id: str = Field(..., description="Canonical asset ID, e.g., 'BFP-101'")
    status: Optional[str] = Field(default=None, description="Filter status: 'active', 'acknowledged', or 'cleared'")
    page_size: int = Field(default=50, description="Page size limit")

class AlarmSummaryInput(BaseModel):
    asset_ids: List[str] = Field(..., description="List of canonical asset IDs")
    start_time: str = Field(default="2026-05-01T00:00:00Z", description="ISO start timestamp")
    end_time: str = Field(default="2026-07-01T00:00:00Z", description="ISO end timestamp")

class CorrelationInput(BaseModel):
    asset_ids: List[str] = Field(..., description="List of 2 or more asset IDs to analyze")
    correlation_method: str = Field(default="cooccurrence", description="Method: 'cooccurrence' or 'lag'")

class CMMSWorkOrdersInput(BaseModel):
    asset_id: Optional[str] = Field(default=None, description="Optional canonical asset ID to filter work orders")
    status: Optional[str] = Field(default=None, description="Filter work orders by status: 'OPEN', 'COMPLETED', 'OVERDUE'")