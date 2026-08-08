"""Sample test payloads matching Postman collection specifications."""

SAMPLE_ASSET_QUERY = "Boiler Feed Pump 101"

EXPECTED_BFP_101_SEARCH_RESPONSE = {
    "results": [
        {"asset_id": "BFP-101", "name": "Boiler Feed Pump 101", "type": "Pump", "unit": "Unit 1", "site": "NorthPlant"}
    ]
}

SAMPLE_SUMMARY_REQUEST = {
    "asset_ids": ["BFP-101"],
    "time_range": {"start_time": "2026-05-01T00:00:00Z", "end_time": "2026-07-01T00:00:00Z"},
    "severity": ["high", "critical"],
    "group_by": ["alarm_name"],
    "kpis": ["alarm_count", "recurring_rate", "avg_ack_delay"]
}