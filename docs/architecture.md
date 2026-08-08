# Maintenance Copilot Architecture & Flow Document

## 1. Request Flow Summary
1. **User Prompt:** The operator submits a query via the Streamlit GUI.
2. **Intent Analysis:** The Copilot Orchestrator parses the prompt and identifies target assets (e.g., `BFP-101`).
3. **MCP Execution:** The orchestrator invokes the candidate FastMCP Server to query the Alarm Management API and CMMS database.
4. **Document RAG Retrieval:** Simultaneously, the query is passed to `DocumentRAGEngine` to pull relevant chunks from indexed operating manuals in ChromaDB.
5. **Grounded Synthesis:** The orchestrator merges structured JSON metrics with unstructured manual citations into a grounded answer.
6. **GUI Presentation:** Results are displayed alongside formatted data tables, citation cards, and an execution trace timeline.

## 2. Security & Trust Boundaries
* All external Alarm API calls pass strictly through the MCP Server interface.
* Prompt-injection guardrails analyze all retrieved document chunks before passing them to the LLM.