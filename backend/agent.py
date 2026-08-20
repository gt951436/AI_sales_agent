import os
import time
from typing import Dict, List
from prompt import SYSTEM_PROMPT
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# Initialize the new google-genai client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Model priority list — tries each in order if previous is unavailable
# All models available on Google AI Studio free tier
MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]

# In-process session store: { session_id: [{\"role\": ..., \"content\": ...}, ...] }
sessions: Dict[str, List[Dict]] = {}


def get_or_create_session(session_id: str) -> List[Dict]:
    if session_id not in sessions:
        sessions[session_id] = []
    return sessions[session_id]


def reset_session(session_id: str) -> None:
    sessions[session_id] = []


def is_conversation_ended(reply: str) -> bool:
    """Heuristic: check if agent's reply signals conversation closure."""
    lower = reply.lower()
    end_phrases = [
        "have a great day", "have a good day", "take care", "wishing you all the best",
        "goodbye", "bye", "you will not hear from us again",
        "apologies for any inconvenience. have a good day",
    ]
    return any(phrase in lower for phrase in end_phrases)


def call_model_with_fallback(contents, system_instruction=None, temperature=0.7, max_output_tokens=512):
    """
    Try each model in MODELS list. On 503 or connection errors, retry with backoff
    or fall back to the next available model.
    """
    last_error = None
    for model_name in MODELS:
        for attempt in range(3):  # Up to 3 retries per model
            try:
                config_kwargs = {
                    "temperature": temperature,
                    "max_output_tokens": max_output_tokens,
                }
                if system_instruction:
                    config_kwargs["system_instruction"] = system_instruction

                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
                return response.text.strip()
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


def chat(session_id: str, user_message: str) -> Dict:
    """
    Processes a user message, appends it to session history,
    calls Gemini with the system prompt and full history,
    and returns the assistant reply.
    """
    history = get_or_create_session(session_id)

    # Append user message
    history.append({"role": "user", "content": user_message})

    # Build the contents list in the format required by google-genai
    contents = []
    for msg in history:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

    try:
        reply = call_model_with_fallback(
            contents=contents,
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
            max_output_tokens=512,
        )
    except Exception as e:
        reply = f"I'm sorry, I'm having a technical issue right now. Please try again in a moment. ({str(e)})"

    # Append assistant reply to history
    history.append({"role": "assistant", "content": reply})

    conversation_ended = is_conversation_ended(reply)

    return {
        "reply": reply,
        "conversation_ended": conversation_ended,
    }


def get_history(session_id: str) -> List[Dict]:
    return sessions.get(session_id, [])
