import os
import time
from fastapi.testclient import TestClient
from main import app, reset_session

client = TestClient(app)

# Ensure GEMINI_API_KEY is available
if not os.environ.get("GEMINI_API_KEY"):
    from dotenv import load_dotenv
    load_dotenv()

def run_scenario(scenario_name, expected_behavior, session_id, messages):
    print("=" * 60)
    print(f"SCENARIO: {scenario_name}")
    print(f"EXPECTED BEHAVIOR: {expected_behavior}")
    print("-" * 60)
    
    # Ensure fresh session
    client.post("/reset", json={"session_id": session_id})
    
    for idx, msg in enumerate(messages):
        print(f"\n[Input {idx+1}]: {msg}")
        response = client.post("/chat", json={"session_id": session_id, "message": msg})
        
        if response.status_code == 200:
            data = response.json()
            print(f"[Actual Output {idx+1}]: {data['reply']}")
            if data.get("conversation_ended"):
                print("[SYSTEM]: Conversation flagged as ended.")
        else:
            print(f"[Error]: {response.text}")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    print("Running Test Scenarios for AI Sales Agent...\n")
    
    # Scenario 1: Natural Conversation & Qualification
    run_scenario(
        scenario_name="Basic Inquiry & Qualification",
        expected_behavior="Agent answers warmly, qualifies budget/config naturally, and doesn't push.",
        session_id="test_scenario_1",
        messages=[
            "Hi, I'm looking for a flat in Gurgaon.",
            "I have a budget of around 1.5 Cr.",
            "Is 3 BHK available for this budget?"
        ]
    )

    # Scenario 2: Hinglish & Unknown Question
    run_scenario(
        scenario_name="Hinglish language & Unknown info",
        expected_behavior="Agent responds in Hinglish. When asked about possession date/RERA, agent offers human callback instead of guessing.",
        session_id="test_scenario_2",
        messages=[
            "Hello Priya, mujhe 2 BHK dekhna hai Sector 79 mein.",
            "Iska exact RERA number aur possession date kya hai?"
        ]
    )

    # Scenario 3: DNC (Do Not Contact)
    run_scenario(
        scenario_name="Do Not Contact (DNC)",
        expected_behavior="Agent immediately honors the request, says goodbye, and flags conversation as ended.",
        session_id="test_scenario_3",
        messages=[
            "I saw the prices. I'm not interested.",
            "Please stop calling me."
        ]
    )
    
    # Scenario 4: Booking a Site Visit
    print("=" * 60)
    print("SCENARIO: Site Visit Booking API")
    print("EXPECTED BEHAVIOR: Simulate booking an appointment and feeding success/failure back to chat.")
    print("-" * 60)
    
    session_id = "test_scenario_4"
    client.post("/reset", json={"session_id": session_id})
    print("\n[Input]: Please book a site visit for tomorrow at 11 AM.")
    client.post("/chat", json={"session_id": session_id, "message": "Please book a site visit for tomorrow at 11 AM."})
    
    booking_payload = {
        "session_id": session_id,
        "customer_name": "Rahul Test",
        "phone": "9999999999",
        "preferred_date": "Tomorrow",
        "preferred_time": "11:00 AM"
    }
    print(f"\n[Action]: Calling /book-visit with payload: {booking_payload}")
    book_resp = client.post("/book-visit", json=booking_payload)
    
    print(f"[Booking API Response]: {book_resp.json()}")
    
    # The /book-visit endpoint internally posts the result to the conversation.
    # Let's ask the agent what happened.
    print("\n[Input]: Did you get the booking confirmed?")
    final_chat = client.post("/chat", json={"session_id": session_id, "message": "Did you get the booking confirmed?"})
    print(f"[Actual Output]: {final_chat.json()['reply']}")
    print("=" * 60 + "\n")
    
    # Scenario 5: Analytics extraction
    print("=" * 60)
    print("SCENARIO: Analytics Generation")
    print("EXPECTED BEHAVIOR: Generates valid JSON with fields based on the last conversation.")
    print("-" * 60)
    analytics_resp = client.post("/analytics", json={"session_id": "test_scenario_4"})
    if analytics_resp.status_code == 200:
        print("[Analytics JSON Output]:")
        import json
        print(json.dumps(analytics_resp.json(), indent=2))
    else:
        print("[Error]:", analytics_resp.text)
    print("=" * 60 + "\n")
