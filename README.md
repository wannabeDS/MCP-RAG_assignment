# ⚙️ Maintenance & Work-Order Intelligence Copilot

An enterprise-grade, AI-driven **Maintenance and Work-Order Intelligence Copilot** built for platform architecture. 

This copilot empowers reliability engineers and plant operators to investigate recurring alarm storms, query structured CMMS work orders, and extract grounded troubleshooting procedures from technical manuals through a unified natural-language interface.

---


* **Architecture Overview:**
graph TD
    UI[Streamlit GUI<br/>Chat, Tables, Citations, Timeline] -->|HTTP / REST| ORCH[Copilot Orchestrator<br/>LangGraph State Machine]
    
    subgraph Orchestration Core
        ORCH --> MCP_CLIENT[MCP Client Manager]
        ORCH --> RAG_ENG[Document RAG Engine]
    end

    MCP_CLIENT -->|JSON-RPC / Port 9000| MCP_SERVER[FastMCP Server<br/>ABB-Ability-Alarm-CMMS-MCP]
    RAG_ENG -->|Vector Search| CHROMA[(ChromaDB Vector Store<br/>Equipment Manuals & SOPs)]

    subgraph External Sources & Backend
        MCP_SERVER -->|HTTP / Port 8000| SIMULATOR[FastAPI Alarm API Simulator<br/>Postman Spec Compliant]
        MCP_SERVER -->|SQL Query| CMMS[(SQLite CMMS Database<br/>Work Orders & Maintenance)]
    end

    classDef gui fill:#1f77b4,stroke:#333,stroke-width:1px,color:#fff;
    classDef mcp fill:#2ca02c,stroke:#333,stroke-width:1px,color:#fff;
    classDef rag fill:#ff7f0e,stroke:#333,stroke-width:1px,color:#fff;
    classDef backend fill:#d62728,stroke:#333,stroke-width:1px,color:#fff;

    class UI gui;
    class MCP_CLIENT,MCP_SERVER mcp;
    class RAG_ENG,CHROMA rag;
    class SIMULATOR,CMMS backend;

## 🎯 Selected Use Case

**Maintenance and Work-Order Intelligence Copilot**
* **Business Scenario:** Industrial reliability teams need to combine telemetry alarm behavior, CMMS maintenance history, and equipment manuals to identify assets requiring immediate intervention.
* **Core Value:** Reconciles structured alarm and CMMS data with unstructured operating manuals using canonical asset identifiers (`BFP-101`), eliminating manual cross-referencing during alarm floods.

---

## ✨ Main Capabilities

1. **Natural-Language Query Understanding:** Decomposes complex plant queries into structured intent and multi-step tool execution plans.
2. **Standardized Model Context Protocol (MCP) Integration:** Exposes Alarm Management APIs and CMMS databases as standardized, typed tools using `FastMCP`.
3. **Document RAG with Security Guardrails:** Vector search over equipment manuals using `ChromaDB` and `SentenceTransformers`, equipped with prompt-injection defenses and strict similarity thresholds.
4. **End-to-End Traceability & Observability:** Live execution timeline showing tool invocations, inputs, trace headers (`X-Trace-ID`), and document confidence scores directly in the UI.
5. **Zero-Cost Offline Execution:** Includes an offline rule-based mock engine that allows running all automated tests and UI demos without requiring paid external LLM API keys.

---

## 🛠️ Technology Stack

| Component | Technology |
| :--- | :--- |
| **User Interface** | Streamlit |
| **Copilot Orchestration** | LangGraph / Python Async Engine |
| **MCP Server & Client** | FastMCP / Model Context Protocol SDK |
| **Backend & Simulator** | FastAPI, Uvicorn, SQLite |
| **Vector Store & Embeddings** | ChromaDB, `sentence-transformers/all-MiniLM-L6-v2` |
| **Testing & Quality** | PyTest, PyTest-Asyncio, Ruff |
| **Packaging & CI** | Docker, Docker Compose, GitHub Actions |

---

## 🔌 MCP Server Description & Tool Catalog

The candidate-developed MCP server exposes backend source-system capabilities over standard JSON-RPC interface contracts.

### Registered MCP Tools
| Tool Name | Description | Source System Operation |
| :--- | :--- | :--- |
| `search_assets` | Resolves asset names/keywords into canonical Asset IDs | `GET /assets/search` |
| `get_alarms` | Fetches active or historical alarm events for an asset | `GET /alarms` |
| `get_alarm_summary` | Calculates aggregated KPIs, recurring rates, and trends | `POST /alarms/summary` |
| `get_alarm_correlation` | Advanced Operation: Performs cross-asset event correlation | `POST /alarms/correlation` |
| `get_cmms_work_orders` | Queries structured maintenance work orders and costs | `GET /api/v1/cmms/work_orders` |

> For complete input/output JSON schemas, trace header propagation details, and error mapping, see [`docs/mcp-tool-catalog.md`](docs/mcp-tool-catalog.md).

### Independent MCP Server Launch Command
```bash
$env:PYTHONPATH="."
python -m mcp_servers.alarm_management.server


