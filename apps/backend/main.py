from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from apps.backend.copilot_core.orchestrator import CopilotOrchestrator

app = FastAPI(title="Maintenance Copilot Backend API", version="1.0.0")
orchestrator = CopilotOrchestrator()

class QueryRequest(BaseModel):
    query: str

@app.post("/api/v1/copilot/query")
async def process_copilot_query(req: QueryRequest):
    try:
        result = await orchestrator.run(req.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("apps.backend.main:app", host="0.0.0.0", port=8500, reload=True)