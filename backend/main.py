import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import (
    ChatRequest, ChatResponse,
    BookingRequest, BookingResponse,
    AnalyticsRequest, AnalyticsResponse,
    ResetRequest,
)
from agent import chat, get_history, reset_session
from booking import simulate_booking
from analytics import generate_analytics

load_dotenv()

app = FastAPI(
    title="Northstar Homes AI Sales Agent",
    description="AI conversational agent for Project Northstar One, Sector 79 Gurugram.",
    version="1.0.0",
)

# Allow all origins for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "agent": "Priya — Northstar Homes AI"}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint. Accepts a user message and returns the AI agent's reply.
    Maintains full conversation history keyed by session_id.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    result = chat(session_id=request.session_id, user_message=request.message)

    return ChatResponse(
        session_id=request.session_id,
        reply=result["reply"],
        conversation_ended=result["conversation_ended"],
    )


@app.post("/book-visit", response_model=BookingResponse)
def book_visit(request: BookingRequest):
    """
    Simulates a site-visit booking. 80% success rate.
    On failure, returns a failure message the agent uses to apologise.
    """
    if not all([request.customer_name, request.phone, request.preferred_date, request.preferred_time]):
        raise HTTPException(status_code=400, detail="All booking fields are required.")

    result = simulate_booking(request)

    # Inject booking outcome as a system message into the conversation
    history = get_history(request.session_id)
    if result.success:
        system_note = (
            f"[SYSTEM] Site visit booking SUCCESSFUL. "
            f"Booking ID: {result.booking_id}. "
            f"Customer: {request.customer_name}, Phone: {request.phone}, "
            f"Date: {request.preferred_date}, Time: {request.preferred_time}. "
            f"Now confirm the booking warmly to the customer."
        )
    else:
        system_note = (
            "[SYSTEM] Site visit booking FAILED due to a technical error. "
            "Apologise sincerely to the customer and tell them the team will confirm manually within a few hours."
        )

    history.append({"role": "user", "content": system_note})

    # Get agent to acknowledge the booking result in conversation
    follow_up = chat(session_id=request.session_id, user_message=system_note)

    return result


@app.post("/analytics", response_model=AnalyticsResponse)
def analytics_endpoint(request: AnalyticsRequest):
    """
    Generates structured analytics from the full conversation history.
    Uses a Gemini model call with JSON mode.
    """
    history = get_history(request.session_id)
    if not history:
        raise HTTPException(status_code=404, detail="No conversation found for this session.")

    return generate_analytics(history)


@app.post("/reset")
def reset_endpoint(request: ResetRequest):
    """
    Clears the conversation history for a session, starting fresh.
    """
    reset_session(request.session_id)
    return {"status": "reset", "session_id": request.session_id}
