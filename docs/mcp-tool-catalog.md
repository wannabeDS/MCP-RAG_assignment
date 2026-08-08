# MCP Tool Catalog – Alarm Management & CMMS Integration

This catalog documents the MCP tools exposed by the `ABB-Ability-Alarm-CMMS-MCP` server.

## 1. `search_assets`
* **Purpose:** Resolves plain text asset names into canonical `asset_id` strings.
* **Input Schema:**
  ```json
  { "query": "string (required)", "limit": "integer (default: 10)" }