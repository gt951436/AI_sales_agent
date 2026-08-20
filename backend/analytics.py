import json
import os
import time
from typing import List, Dict
from models import AnalyticsResponse
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# Initialize the new google-genai client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Model priority list — tries each in order if previous is unavailable
# All models available on Google AI Studio free tier
MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]

ANALYTICS_PROMPT = """
You are a CRM analytics engine. Analyse the following real-estate sales conversation and extract structured data.

Return ONLY a valid JSON object with exactly these fields (use null if unknown):
{
  "customer_name": string or null,
  "phone": string or null,
  "language_used": "English" | "Hindi" | "Hinglish" | "Unknown",
  "configuration_interest": "2BHK" | "3BHK" | "Both" | "Unknown",
  "budget_range": string or null,
  "interest_level": "hot" | "warm" | "cold",
  "purpose": "self-use" | "investment" | "unknown",
  "timeline": "immediate" | "3-6 months" | "exploring" | "unknown",
  "site_visit_status": "booked" | "declined" | "pending",
  "follow_up_required": true | false,
  "follow_up_date": string or null,
  "lead_qualified": true | false,
  "objections_raised": [list of strings],
  "dnc_requested": true | false,
  "escalation_requested": true | false,
  "conversation_summary": string (2-3 sentences),
  "sentiment": "positive" | "neutral" | "negative",
  "total_messages": integer
}

Definitions:
- interest_level hot: asked detailed questions, willing to visit, positive signals
- interest_level warm: showed some interest but hesitant or needs follow-up
- interest_level cold: uninterested, DNC, or just browsing
- lead_qualified: true if budget, configuration, and timeline are all known
- follow_up_required: true if customer asked for callback, or interest is warm/hot but no visit booked

Here is the conversation to analyse:
"""


def call_analytics_with_fallback(prompt_text: str) -> str:
    """
    Try each model in MODELS list. On 503 or connection errors, retry with backoff
    or fall back to the next available model.
    """
    last_error = None
    for model_name in MODELS:
        for attempt in range(3):  # Up to 3 retries per model
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt_text,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0,
                    ),
                )
                return response.text
            except Exception as e:
                last_error = e
                err_str = str(e)
                # Retry on transient errors (503, connection reset)
                if "503" in err_str or "10054" in err_str or "UNAVAILABLE" in err_str:
                    wait = 2 ** attempt  # 1s, 2s, 4s
                    print(f"[Retry] Model {model_name} unavailable (attempt {attempt+1}). Retrying in {wait}s...")
                    time.sleep(wait)
                    continue
                # For other errors (404 model not found, etc.), break and try next model
                break

    raise last_error


def generate_analytics(messages: List[Dict]) -> AnalyticsResponse:
    """
    Sends the conversation transcript to Gemini in JSON mode
    and returns structured analytics.
    """
    conversation_text = ""
    total_messages = 0
    for msg in messages:
        if msg["role"] == "user":
            conversation_text += f"Customer: {msg['content']}\n"
            total_messages += 1
        elif msg["role"] == "assistant":
            conversation_text += f"Priya (Agent): {msg['content']}\n"

    if not conversation_text.strip():
        return AnalyticsResponse(total_messages=0)

    try:
        raw = call_analytics_with_fallback(
            ANALYTICS_PROMPT + conversation_text + "\nGenerate the analytics JSON now."
        )
        data = json.loads(raw)
        data["total_messages"] = total_messages
        return AnalyticsResponse(**data)

    except Exception as e:
        # Return partial analytics on failure
        return AnalyticsResponse(
            total_messages=total_messages,
            conversation_summary=f"Analytics generation failed: {str(e)}",
        )
