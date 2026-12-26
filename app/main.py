
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.agent.graph import ask_agent


app = FastAPI(
    title="GoAified Helpdesk API",
    description="HR and IT Helpdesk Assistant powered by RAG, MCP and LangGraph",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"


@app.get("/")
def home():
    return {
        "message": "Welcome to GoAified Helpdesk API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        result = ask_agent(
            request.question,
            session_id=request.session_id
        )

        if isinstance(result, dict):
            return result

        return {
            "answer": result,
            "sources": []
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question."
        ) from error

