import random
import uuid
from models import BookingRequest, BookingResponse


def simulate_booking(request: BookingRequest) -> BookingResponse:
    """
    Simulates a site-visit booking with an 80% success rate.
    In a real system this would call a CRM or calendar API.
    """
    success = random.random() < 0.80  # 80% success rate

    if success:
        booking_id = f"NSH-{uuid.uuid4().hex[:8].upper()}"
        return BookingResponse(
            success=True,
            message=(
                f"Site visit confirmed for {request.customer_name} on "
                f"{request.preferred_date} at {request.preferred_time}. "
                f"Booking ID: {booking_id}."
            ),
            booking_id=booking_id,
        )
    else:
        return BookingResponse(
            success=False,
            message=(
                "We're sorry, there was a technical issue with the booking system. "
                "Our team will personally confirm your slot within the next few hours."
            ),
            booking_id=None,
        )
