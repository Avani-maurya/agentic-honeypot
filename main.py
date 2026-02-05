from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Header, HTTPException
import os
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import re
security = HTTPBearer()
API_KEY = os.getenv("API_KEY", "demo-secret-key")

app = FastAPI(
    title="Agentic Honeypot API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# ---- Data Models ----

class Message(BaseModel):
    sender: str
    message: str

class ScamRequest(BaseModel):
    conversation_id: str
    message: str
    history: List[Message] = []

# ---- Routes ----

@app.get("/")
def home():
    return {"message": "Agentic Honeypot API is running"}
def detect_scam(message: str):
    scam_keywords = [
        "kyc", "blocked", "urgent", "verify",
        "account", "suspend", "click", "link"
    ]

    msg = message.lower()

    matches = sum(1 for word in scam_keywords if word in msg)

    is_scam = matches >= 2
    confidence = round(matches / len(scam_keywords), 2)

    return is_scam, confidence

def agent_reply(message: str):
    replies = [
        "I already submitted my KYC last month. Which bank branch are you calling from?",
        "I’m a bit busy right now. Can you explain what exactly is the issue?",
        "My app is not opening. Can you send the details again?",
        "I don’t understand this properly. Is there any reference number?"
    ]

    return replies[hash(message) % len(replies)]

def extract_intelligence(text: str):
    bank_accounts = re.findall(r"\b\d{9,18}\b", text)
    upi_ids = re.findall(r"[\w.-]+@[\w]+", text)
    urls = re.findall(r"https?://[^\s]+", text)

    return {
        "bank_accounts": bank_accounts,
        "upi_ids": upi_ids,
        "phishing_urls": urls
    }

def engagement_metrics(history):
    turns = len(history) + 1
    duration_seconds = turns * 30  # simulate 30s per turn

    return {
        "conversation_turns": turns,
        "engagement_duration_seconds": duration_seconds
    }

def verify_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )

@app.post("/api/message")
def receive_message(
    data: ScamRequest,
    auth: HTTPAuthorizationCredentials = Depends(verify_api_key)
):
    is_scam, confidence = detect_scam(data.message)
    intelligence = extract_intelligence(data.message)
    metrics = engagement_metrics(data.history)

    response = {
        "conversation_id": data.conversation_id,
        "scam_detected": is_scam,
        "confidence_score": confidence,
        "agent_activated": is_scam,
        "engagement_metrics": metrics,
        "extracted_intelligence": intelligence
    }

    if is_scam:
        response["agent_reply"] = agent_reply(data.message)
    else:
        response["agent_reply"] = "Thank you for the information."

    return response
