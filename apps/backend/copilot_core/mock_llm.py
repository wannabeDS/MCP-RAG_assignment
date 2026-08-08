import os
import json
from typing import Dict, Any, List
from mcp_servers.alarm_management.tools.alarm_tools import (
    execute_search_assets, execute_get_alarms, execute_get_alarm_summary, execute_get_work_orders
)
from mcp_servers.alarm_management.schemas.mcp_schemas import (
    AssetSearchInput, AlarmRetrievalInput, AlarmSummaryInput, CMMSWorkOrdersInput
)
from rag.retrieval.retriever import DocumentRAGEngine

class MockLLMOrchestrator:
    def __init__(self):
        self.rag_engine = DocumentRAGEngine()

    async def process_query(self, query: str) -> Dict[str, Any]:
        """Executes the mandatory combined workflow: MCP Asset Search -> MCP Alarms -> MCP CMMS -> RAG Search -> Grounded Synthesis."""
        trace = []
        
        # Step 1: Asset Resolution via MCP
        trace.append({"step": 1, "tool": "search_assets", "input": {"query": "BFP-101"}})
        search_res = await execute_search_assets(AssetSearchInput(query="BFP-101"))
        asset_id = search_res["results"][0]["asset_id"] if search_res.get("results") else "BFP-101"

        # Step 2: Get Alarm History via MCP
        trace.append({"step": 2, "tool": "get_alarms", "input": {"asset_id": asset_id, "status": "active"}})
        alarms_res = await execute_get_alarms(AlarmRetrievalInput(asset_id=asset_id))

        # Step 3: Get Work Orders via MCP
        trace.append({"step": 3, "tool": "get_cmms_work_orders", "input": {"asset_id": asset_id}})
        cmms_res = await execute_get_work_orders(CMMSWorkOrdersInput(asset_id=asset_id))

        # Step 4: RAG Document Retrieval
        trace.append({"step": 4, "service": "DocumentRAGEngine", "input": "High Vibration Operating Procedure"})
        rag_res = self.rag_engine.retrieve("High Vibration Operating Procedure BFP-101", top_k=2)

        # Step 5: Grounded Answer Synthesis
        summary_text = (
            f"### Investigation Findings for {asset_id} (Boiler Feed Pump 101)\n\n"
            f"- **Alarm Status:** Found {alarms_res.get('total', 0)} active/historical high-severity alarms. "
            f"Top recurring event: `HIGH_VIBRATION` (radial vibration > 7.2 mm/s).\n"
            f"- **Maintenance Status:** CMMS query returned {cmms_res.get('total_count', 0)} work orders. "
            f"Work Order **WO-902** ('Vibration Anomaly Investigation') is currently **CRITICAL / OPEN**.\n"
            f"- **Recommended SOP Actions:** Based on equipment operating manual procedures, inspect drive end bearing housing temperature, "
            f"renew lubrication seals, and perform laser alignment verification on the drive shaft coupling."
        )

        return {
            "query": query,
            "answer": summary_text,
            "asset_id": asset_id,
            "alarms": alarms_res.get("data", []),
            "work_orders": cmms_res.get("work_orders", []),
            "citations": rag_res,
            "execution_trace": trace
        }