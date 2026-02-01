"""
Seat model: represents a single seat on a flight.
Stored in HashTable with key (flight_id, seat_number).
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class SeatClass(str, Enum):
    ECONOMY = "economy"
    BUSINESS = "business"
    FIRST = "first"


@dataclass
class Seat:
    """Single seat on a flight."""
    flight_id: str
    seat_number: str   # e.g. "12A", "1B"
    seat_class: SeatClass
    row: int
    column: int        # for layout (0 = A, 1 = B, ...)
    is_booked: bool = False
    passenger_name: Optional[str] = None
    passenger_email: Optional[str] = None
    booking_id: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "flight_id": self.flight_id,
            "seat_number": self.seat_number,
            "seat_class": self.seat_class.value,
            "row": self.row,
            "column": self.column,
            "is_booked": self.is_booked,
            "passenger_name": self.passenger_name,
            "passenger_email": self.passenger_email,
            "booking_id": self.booking_id,
        }
