"""
Booking and cancellation with waitlist handling.
Uses: HashTable for seat lookup/update, Queue for waitlist (FIFO).
Handles: full flights -> waitlist; cancellation -> offer to first in queue.
"""

from typing import Optional

from backend.data_structures import HashTable, Queue
from backend.data_structures.queue import WaitlistEntry
from backend.models import Flight, Seat, SeatClass


def book_seat(
    flight_id: str,
    seat_number: str,
    passenger_name: str,
    passenger_email: str,
    seat_class: str,
    flights: dict,
    seat_table: HashTable,
    waitlist_queues: dict[str, Queue],
    next_booking_id_fn,
) -> dict:
    """
    Book a specific seat if available. Returns {success, message, booking_id?, seat_number?}.
    If seat not available or flight full, adds to waitlist (queue).
    """
    flight = flights.get(flight_id)
    if not flight:
        return {"success": False, "message": "Flight not found."}

    seat = seat_table.get(flight_id, seat_number)
    if not seat:
        return {"success": False, "message": f"Seat {seat_number} not found on this flight."}

    if seat.is_booked:
        # Add to waitlist instead of failing
        return add_to_waitlist(
            flight_id, passenger_name, passenger_email, seat_class,
            waitlist_queues, next_booking_id_fn,
        )

    # Check overbooking: we allow booking up to total_seats (no overbooking by default)
    available = sum(1 for s in seat_table.get_all_for_flight(flight_id) if not s.is_booked)
    if available <= 0:
        return add_to_waitlist(
            flight_id, passenger_name, passenger_email, seat_class,
            waitlist_queues, next_booking_id_fn,
        )

    booking_id = next_booking_id_fn()
    seat.is_booked = True
    seat.passenger_name = passenger_name
    seat.passenger_email = passenger_email
    seat.booking_id = booking_id
    seat_table.put(flight_id, seat_number, seat)

    return {
        "success": True,
        "message": "Seat booked successfully.",
        "booking_id": booking_id,
        "seat_number": seat_number,
        "flight_id": flight_id,
    }


def add_to_waitlist(
    flight_id: str,
    passenger_name: str,
    passenger_email: str,
    seat_class: str,
    waitlist_queues: dict[str, Queue],
    next_booking_id_fn,
) -> dict:
    """Add passenger to FIFO waitlist queue."""
    if flight_id not in waitlist_queues:
        waitlist_queues[flight_id] = Queue()
    entry = WaitlistEntry(
        passenger_name=passenger_name,
        passenger_email=passenger_email,
        flight_id=flight_id,
        requested_seat_class=seat_class,
    )
    waitlist_queues[flight_id].enqueue(entry)
    booking_id = next_booking_id_fn()
    return {
        "success": True,
        "message": "Flight/seat full. You have been added to the waitlist (FIFO).",
        "booking_id": booking_id,
        "waitlisted": True,
        "flight_id": flight_id,
    }


def cancel_booking(
    flight_id: str,
    seat_number: Optional[str],
    booking_id: str,
    flights: dict,
    seat_table: HashTable,
    waitlist_queues: dict[str, Queue],
) -> dict:
    """
    Cancel a booking by booking_id (and optionally flight_id/seat_number).
    If seat_number known, frees that seat and offers it to first person in waitlist queue.
    """
    if seat_number:
        seat = seat_table.get(flight_id, seat_number)
        if not seat:
            return {"success": False, "message": "Seat not found."}
        if not seat.is_booked or seat.booking_id != booking_id:
            return {"success": False, "message": "Booking not found or already cancelled."}
        # Free the seat
        seat.is_booked = False
        seat.passenger_name = None
        seat.passenger_email = None
        seat.booking_id = None
        seat_table.put(flight_id, seat_number, seat)

        # Offer to first in waitlist (real-time update: they would get notification in real app)
        queue = waitlist_queues.get(flight_id)
        if queue and not queue.is_empty():
            first = queue.dequeue()
            # Auto-assign to this passenger (simplified: use same seat)
            seat.is_booked = True
            seat.passenger_name = first.passenger_name
            seat.passenger_email = first.passenger_email
            seat.booking_id = f"W-{booking_id}"  # mark as from waitlist
            seat_table.put(flight_id, seat_number, seat)
            return {
                "success": True,
                "message": "Booking cancelled. Seat reassigned to first passenger on waitlist.",
            }
        return {"success": True, "message": "Booking cancelled. Seat is now available."}

    # Search by booking_id across all seats of this flight
    seats = seat_table.get_all_for_flight(flight_id)
    for s in seats:
        if s.booking_id == booking_id:
            return cancel_booking(
                flight_id, s.seat_number, booking_id,
                flights, seat_table, waitlist_queues,
            )
    return {"success": False, "message": "Booking ID not found for this flight."}


def get_waitlist(flight_id: str, waitlist_queues: dict[str, Queue]) -> list[dict]:
    """Return waitlist entries for a flight (front to rear)."""
    q = waitlist_queues.get(flight_id)
    if not q:
        return []
    return [
        {
            "passenger_name": e.passenger_name,
            "passenger_email": e.passenger_email,
            "requested_seat_class": e.requested_seat_class,
        }
        for e in q.to_list()
    ]
