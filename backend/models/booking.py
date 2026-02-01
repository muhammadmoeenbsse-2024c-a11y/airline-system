"""
Booking model: links passenger to a seat (or waitlist).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Booking:
    """A confirmed or waitlisted reservation."""
    booking_id: str
    flight_id: str
    passenger_name: str
    passenger_email: str
    seat_number: Optional[str] = None   # None if waitlisted
    seat_class: str = "economy"
    is_waitlisted: bool = False
    status: str = "confirmed"  # confirmed, cancelled, waitlisted

    def to_dict(self) -> dict:
        return {
            "booking_id": self.booking_id,
            "flight_id": self.flight_id,
            "passenger_name": self.passenger_name,
            "passenger_email": self.passenger_email,
            "seat_number": self.seat_number,
            "seat_class": self.seat_class,
            "is_waitlisted": self.is_waitlisted,
            "status": self.status,
        }
