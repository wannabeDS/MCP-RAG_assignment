import pytest
from pydantic import ValidationError
from mcp_servers.alarm_management.schemas.mcp_schemas import (
    AssetSearchInput, AlarmRetrievalInput, AlarmSummaryInput, CMMSWorkOrdersInput
)

def test_asset_search_input_validation():
    payload = AssetSearchInput(query="Boiler Feed Pump 101", limit=5)
    assert payload.query == "Boiler Feed Pump 101"
    assert payload.limit == 5

def test_alarm_retrieval_input_defaults():
    payload = AlarmRetrievalInput(asset_id="BFP-101")
    assert payload.asset_id == "BFP-101"
    assert payload.status is None
    assert payload.page_size == 50

def test_invalid_asset_search_input():
    with pytest.raises(ValidationError):
        # query is required
        AssetSearchInput()