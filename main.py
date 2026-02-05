from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="Agentic Honeypot API",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
    redoc_url="/redoc"
)

# ---------- Models ----------

class HistoryItem(BaseModel):
    sender: str
    message: str

class ScamRequest(BaseModel):
    conversation_id: str
    message: str
    history: List[HistoryItem] = []

# ---------- Auth ----------

API_KEY = "demo-secret-key"

def verify_api_key(authorization: Optional[str] = Header(None)):
    if authorization != f"Bearer {API_KEY}":
        raise HTTPException(status_code=401, detail="Missing or invalid API key")

# ---------- Routes ----------

@app.get("/")
def home():
    return {"message": "Agentic Honeypot API is running"}

@app.post("/api/message", dependencies=[verify_api_key])
def receive_message(data: ScamRequest):
    return {
        "conversation_id": data.conversation_id,
        "scam_detected": True,
        "confidence_score": 0.5,
        "agent_activated": True,
        "agent_reply": "Please explain the issue in more detail."
    }
