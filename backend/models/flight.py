"""
Flight model: route, date, capacity, and pricing.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Flight:
    """Flight with origin, destination, date, and capacity info."""
    flight_id: str
    origin: str       # city code
    destination: str
    date: str         # YYYY-MM-DD
    departure_time: str
    arrival_time: str
    economy_price: float
    business_price: float
    first_price: float
    total_seats: int  # total capacity (used for overbooking check)
    flight_type: str = "domestic"  # "domestic" (Pakistan) or "international"

    def to_dict(self) -> dict:
        return {
            "flight_id": self.flight_id,
            "origin": self.origin,
            "destination": self.destination,
            "date": self.date,
            "departure_time": self.departure_time,
            "arrival_time": self.arrival_time,
            "economy_price": self.economy_price,
            "business_price": self.business_price,
            "first_price": self.first_price,
            "total_seats": self.total_seats,
            "flight_type": self.flight_type,
        }
