"""
Flight search and seat map services.
Uses: Graph for route/destination/date search, HashTable for seat lookup.
"""

from typing import Optional

from backend.data_structures import Graph, HashTable
from backend.models import Flight, Seat, SeatClass


def search_flights(
    graph: Graph,
    flights: dict[str, Flight],
    destination: Optional[str] = None,
    date: Optional[str] = None,
    max_price: Optional[float] = None,
    origin: Optional[str] = None,
) -> list[dict]:
    """
    Search flights by destination, date, and/or max price.
    Uses graph to get edges (flight_ids) then enriches with flight details.
    """
    result = []
    if origin and destination and date:
        edges = graph.get_outgoing_flights(origin, to_city=destination, date=date)
    elif origin and destination:
        edges = graph.get_outgoing_flights(origin, to_city=destination)
    elif origin:
        edges = graph.get_edges_from(origin)
    else:
        # No origin: collect all flights and filter
        edges = []
        for f in flights.values():
            result.append(_flight_to_search_result(f, 0))
        if destination:
            result = [r for r in result if r["destination"] == destination]
        if date:
            result = [r for r in result if r["date"] == date]
        if max_price is not None:
            result = [r for r in result if r.get("economy_price", 0) <= max_price]
        return result

    for e in edges:
        f = flights.get(e.flight_id)
        if not f:
            continue
        if date and f.date != date:
            continue
        if max_price is not None and f.economy_price > max_price:
            continue
        result.append(_flight_to_search_result(f, e.price))
    return result


def _flight_to_search_result(f: Flight, _price: float) -> dict:
    out = f.to_dict()
    out["economy_price"] = f.economy_price
    out["business_price"] = f.business_price
    out["first_price"] = f.first_price
    return out


def get_seat_map(seat_table: HashTable, flight_id: str) -> list[dict]:
    """
    Get all seats for a flight (hash-based lookup by flight_id).
    Returns list of seat dicts for visualization.
    """
    seats = seat_table.get_all_for_flight(flight_id)
    return [s.to_dict() if hasattr(s, "to_dict") else _seat_to_dict(s) for s in seats]


def _seat_to_dict(s) -> dict:
    return {
        "flight_id": s.flight_id,
        "seat_number": s.seat_number,
        "seat_class": getattr(s.seat_class, "value", str(s.seat_class)),
        "row": s.row,
        "column": s.column,
        "is_booked": s.is_booked,
        "passenger_name": s.passenger_name,
        "passenger_email": s.passenger_email,
        "booking_id": s.booking_id,
    }


def get_seat(seat_table: HashTable, flight_id: str, seat_number: str) -> Optional[Seat]:
    """O(1) seat lookup via hash table."""
    return seat_table.get(flight_id, seat_number)


def count_available(seat_table: HashTable, flight_id: str) -> int:
    """Count available seats for a flight."""
    seats = seat_table.get_all_for_flight(flight_id)
    return sum(1 for s in seats if not s.is_booked)
