import streamlit as st
import asyncio
import httpx
import os

st.set_page_config(
    page_title="ABB Ability™ Genix - Maintenance Copilot",
    page_icon="⚙️",
    layout="wide"
)

BACKEND_URL = os.getenv("COPILOT_BACKEND_URL", "http://localhost:8500")

# Header & Branding
st.title("⚙️ Maintenance & Work-Order Intelligence Copilot")
st.caption("Powered by Model Context Protocol (MCP) Tools & Document RAG | ABB Ability™ Genix Platform")

# Sidebar Configuration & Telemetry
with st.sidebar:
    st.header("🔧 System Configuration")
    st.info(f"**LLM Provider:** `{os.getenv('LLM_PROVIDER', 'mock').upper()}`")
    st.info(f"**MCP Server:** `{os.getenv('MCP_SERVER_URL', 'http://localhost:9000')}`")
    st.success("✅ Alarm Management API: Online")
    st.success("✅ CMMS Database: Connected")
    st.success("✅ Vector Store Index: Ready")

# Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Sample Quick Prompts
st.markdown("##### 💡 Try Example Prompts:")
col1, col2 = st.columns(2)
with col1:
    if st.button("🔍 Investigate BFP-101 Recurring Alarms & Manuals"):
        st.session_state.user_input = "Investigate recurring high-severity alarms for Boiler Feed Pump 101 over the last 90 days, identify likely contributing factors, retrieve the relevant operating procedure, and provide recommended actions with source evidence."
with col2:
    if st.button("📊 Compare Alarm Burden with CMMS Work Orders"):
        st.session_state.user_input = "Which high-criticality pumps had recurring alarms and recent maintenance work?"

# Query Input Handler
prompt = st.chat_input("Ask a maintenance or alarm investigation question...")
if hasattr(st.session_state, "user_input") and st.session_state.user_input:
    prompt = st.session_state.user_input
    del st.session_state.user_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Executing MCP Tool Discovery, API Chaining & Document RAG..."):
            async def fetch_response():
                async with httpx.AsyncClient(timeout=30.0) as client:
                    res = await client.post(f"{BACKEND_URL}/api/v1/copilot/query", json={"query": prompt})
                    return res.json()
            
            try:
                data = asyncio.run(fetch_response())
                
                # 1. Main Answer Output
                st.markdown(data["answer"])
                
                # 2. Structured Data Tables (Tabbed)
                tab1, tab2, tab3, tab4 = st.tabs(["🚨 Active Alarms", "📋 CMMS Work Orders", "📚 RAG Citations", "⏱️ MCP Execution Trace"])
                
                with tab1:
                    st.subheader("Alarm Management API Data (via MCP)")
                    if data.get("alarms"):
                        st.dataframe(data["alarms"], use_container_width=True)
                    else:
                        st.info("No active alarms returned.")

                with tab2:
                    st.subheader("Structured Maintenance Records (CMMS)")
                    if data.get("work_orders"):
                        st.dataframe(data["work_orders"], use_container_width=True)
                    else:
                        st.info("No work orders returned.")

                with tab3:
                    st.subheader("Retrieved Manual Chunks & Citations")
                    for citation in data.get("citations", []):
                        with st.expander(f"📄 {citation['source']} (Confidence: {citation['confidence_score']})"):
                            st.write(citation["content"])
                            st.caption(f"Citation ID: `{citation['citation']}`")

                with tab4:
                    st.subheader("MCP Tool Execution Timeline")
                    for step in data.get("execution_trace", []):
                        st.code(f"Step {step['step']}: {step.get('tool') or step.get('service')} -> Input: {step['input']}", language="json")

                st.session_state.messages.append({"role": "assistant", "content": data["answer"]})
                
            except Exception as e:
                st.error(f"Failed to connect to Copilot Backend: {str(e)}")