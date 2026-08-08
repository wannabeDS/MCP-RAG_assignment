from fastmcp import FastMCP
import asyncio
from mcp_servers.alarm_management.schemas.mcp_schemas import (
    AssetSearchInput, AlarmRetrievalInput, AlarmSummaryInput, CorrelationInput, CMMSWorkOrdersInput
)
from mcp_servers.alarm_management.tools.alarm_tools import (
    execute_search_assets, execute_get_alarms, execute_get_alarm_summary, execute_get_correlation, execute_get_work_orders
)

mcp = FastMCP("ABB-Ability-Alarm-CMMS-MCP")

@mcp.tool(name="search_assets", description="Search enterprise asset catalog by keyword to resolve canonical Asset IDs")
async def search_assets(query: str, limit: int = 10) -> dict:
    input_data = AssetSearchInput(query=query, limit=limit)
    return await execute_search_assets(input_data)

@mcp.tool(name="get_alarms", description="Retrieve active or historical alarm events for a specific asset")
async def get_alarms(asset_id: str, status: str = None, page_size: int = 50) -> dict:
    input_data = AlarmRetrievalInput(asset_id=asset_id, status=status, page_size=page_size)
    return await execute_get_alarms(input_data)

@mcp.tool(name="get_alarm_summary", description="Get aggregated alarm metrics, recurring rates, and trends for assets")
async def get_alarm_summary(asset_ids: list, start_time: str = "2026-05-01T00:00:00Z", end_time: str = "2026-07-01T00:00:00Z") -> dict:
    input_data = AlarmSummaryInput(asset_ids=asset_ids, start_time=start_time, end_time=end_time)
    return await execute_get_alarm_summary(input_data)

@mcp.tool(name="get_alarm_correlation", description="Advanced Operation: Perform cross-asset event correlation and root-cause analysis")
async def get_alarm_correlation(asset_ids: list, correlation_method: str = "cooccurrence") -> dict:
    input_data = CorrelationInput(asset_ids=asset_ids, correlation_method=correlation_method)
    return await execute_get_correlation(input_data)

@mcp.tool(name="get_cmms_work_orders", description="Query structured maintenance work orders, status, and costs from CMMS database")
async def get_cmms_work_orders(asset_id: str = None, status: str = None) -> dict:
    input_data = CMMSWorkOrdersInput(asset_id=asset_id, status=status)
    return await execute_get_work_orders(input_data)

if __name__ == "__main__":
    mcp.run()