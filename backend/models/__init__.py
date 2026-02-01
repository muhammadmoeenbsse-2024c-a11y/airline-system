"""
Domain models for the airline reservation system.
"""

from .flight import Flight
from .seat import Seat, SeatClass
from .booking import Booking

__all__ = ["Flight", "Seat", "SeatClass", "Booking"]
