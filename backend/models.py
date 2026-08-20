from pydantic import BaseModel
from typing import Optional, List


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    conversation_ended: bool = False


class BookingRequest(BaseModel):
    session_id: str
    customer_name: str
    phone: str
    preferred_date: str
    preferred_time: str


class BookingResponse(BaseModel):
    success: bool
    message: str
    booking_id: Optional[str] = None


class AnalyticsRequest(BaseModel):
    session_id: str


class AnalyticsResponse(BaseModel):
    customer_name: Optional[str] = None
    phone: Optional[str] = None
    language_used: Optional[str] = None
    configuration_interest: Optional[str] = None   # 2BHK / 3BHK / Both / Unknown
    budget_range: Optional[str] = None
    interest_level: Optional[str] = None            # hot / warm / cold
    purpose: Optional[str] = None                   # self-use / investment / unknown
    timeline: Optional[str] = None                  # immediate / 3-6 months / exploring
    site_visit_status: Optional[str] = None         # booked / declined / pending
    follow_up_required: bool = False
    follow_up_date: Optional[str] = None
    lead_qualified: bool = False
    objections_raised: List[str] = []
    dnc_requested: bool = False
    escalation_requested: bool = False
    conversation_summary: Optional[str] = None
    sentiment: Optional[str] = None                 # positive / neutral / negative
    total_messages: int = 0


class ResetRequest(BaseModel):
    session_id: str
