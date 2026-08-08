import pytest
import asyncio
from rag.ingestion.ingest import run_ingestion
from apps.backend.copilot_core.orchestrator import CopilotOrchestrator

@pytest.fixture(scope="module", autouse=True)
def initialize_rag_data():
    """Builds vector database index before running E2E test."""
    run_ingestion()

@pytest.mark.asyncio
async def test_bfp_101_mandatory_acceptance_scenario():
    orchestrator = CopilotOrchestrator()
    query = (
        "Investigate recurring high-severity alarms for Boiler Feed Pump 101 over the last 90 days, "
        "identify likely contributing factors, retrieve the relevant operating procedure, "
        "and provide recommended actions with source evidence."
    )
    
    response = await orchestrator.run(query)
    
    # 1. Verify Grounded Synthesis Output
    assert "BFP-101" in response["answer"]
    assert "HIGH_VIBRATION" in response["answer"]
    
    # 2. Verify MCP Tool Trace Chaining
    trace = response["execution_trace"]
    tool_names = [t.get("tool") or t.get("service") for t in trace]
    assert "search_assets" in tool_names
    assert "get_alarms" in tool_names
    assert "get_cmms_work_orders" in tool_names
    assert "DocumentRAGEngine" in tool_names
    
    # 3. Verify Structured Data Payloads
    assert len(response["alarms"]) > 0
    assert len(response["work_orders"]) > 0
    
    # 4. Verify RAG Citation Formatting
    assert len(response["citations"]) > 0
    assert "BFP_101_Operating_Procedure.md" in response["citations"][0]["source"]
    assert response["citations"][0]["confidence_score"] > 0.3
    
    print("\n✅ Mandatory Combined MCP + RAG End-to-End Acceptance Scenario Passed!")