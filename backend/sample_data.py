"""
Sample dataset for the Airline Reservation System.
Domestic: Pakistan provinces (Sindh, Punjab, KPK, Balochistan, Islamabad, etc.)
International: Pakistan to Dubai, London, Istanbul, Kuala Lumpur, Beijing, etc.
"""

from backend.data_structures import HashTable, Queue, Graph
from backend.models import Flight, Seat, SeatClass

# In-memory stores (injected by app)
flights_store: dict[str, Flight] = {}
seat_hash: HashTable | None = None
route_graph: Graph | None = None
waitlist_queues: dict[str, Queue] = {}
booking_counter: list[int] = [1000]


def _make_seats(flight_id: str, economy_rows: int, business_rows: int, first_rows: int) -> list[Seat]:
    """Generate seat layout: first class (1–2), business (3–5), economy (6–N)."""
    seats = []
    row = 1
    cols = ["A", "B", "C", "D", "E", "F"]
    for r in range(first_rows):
        for c, col in enumerate(cols[:4]):
            seat = Seat(
                flight_id=flight_id,
                seat_number=f"{row}{col}",
                seat_class=SeatClass.FIRST,
                row=row,
                column=c,
            )
            seats.append(seat)
        row += 1
    for r in range(business_rows):
        for c, col in enumerate(cols):
            seat = Seat(
                flight_id=flight_id,
                seat_number=f"{row}{col}",
                seat_class=SeatClass.BUSINESS,
                row=row,
                column=c,
            )
            seats.append(seat)
        row += 1
    for r in range(economy_rows):
        for c, col in enumerate(cols):
            seat = Seat(
                flight_id=flight_id,
                seat_number=f"{row}{col}",
                seat_class=SeatClass.ECONOMY,
                row=row,
                column=c,
            )
            seats.append(seat)
        row += 1
    return seats


def load_sample_data(
    flights: dict[str, Flight],
    seat_table: HashTable,
    graph: Graph,
    waitlists: dict[str, Queue],
) -> None:
    """
    Load sample flights:
    - Domestic: Pakistan provinces (Karachi, Lahore, Islamabad, Peshawar, Quetta, Faisalabad, Multan, Sialkot)
    - International: Pakistan to Dubai, London, Istanbul, Kuala Lumpur, Beijing
    """
    # Pakistan city codes (provinces / major cities)
    # KHI=Karachi (Sindh), LHE=Lahore (Punjab), ISB=Islamabad, PEW=Peshawar (KPK), QTA=Quetta (Balochistan),
    # LYP=Faisalabad (Punjab), MUX=Multan (Punjab), SKT=Sialkot (Punjab)

    # ---- Domestic flights (Pakistan provinces) ----
    domestic = [
        Flight("PK101", "KHI", "LHE", "2025-02-15", "08:00", "10:00", 85.0, 185.0, 350.0, 48, "domestic"),   # Karachi - Lahore
        Flight("PK102", "LHE", "KHI", "2025-02-15", "14:00", "16:00", 85.0, 185.0, 350.0, 48, "domestic"),
        Flight("PK103", "KHI", "ISB", "2025-02-15", "09:00", "11:30", 95.0, 195.0, 380.0, 48, "domestic"),   # Karachi - Islamabad
        Flight("PK104", "ISB", "KHI", "2025-02-16", "08:00", "10:30", 95.0, 195.0, 380.0, 48, "domestic"),
        Flight("PK105", "LHE", "ISB", "2025-02-15", "10:00", "11:00", 45.0, 95.0, 180.0, 36, "domestic"),    # Lahore - Islamabad
        Flight("PK106", "ISB", "LHE", "2025-02-16", "12:00", "13:00", 45.0, 95.0, 180.0, 36, "domestic"),
        Flight("PK107", "ISB", "PEW", "2025-02-15", "11:00", "12:00", 55.0, 115.0, 220.0, 36, "domestic"),    # Islamabad - Peshawar (KPK)
        Flight("PK108", "PEW", "ISB", "2025-02-16", "09:00", "10:00", 55.0, 115.0, 220.0, 36, "domestic"),
        Flight("PK109", "KHI", "QTA", "2025-02-15", "13:00", "15:00", 75.0, 165.0, 320.0, 36, "domestic"),    # Karachi - Quetta (Balochistan)
        Flight("PK110", "QTA", "KHI", "2025-02-16", "10:00", "12:00", 75.0, 165.0, 320.0, 36, "domestic"),
        Flight("PK111", "LHE", "LYP", "2025-02-15", "16:00", "16:45", 35.0, 75.0, 140.0, 36, "domestic"),    # Lahore - Faisalabad (Punjab)
        Flight("PK112", "LYP", "LHE", "2025-02-16", "08:00", "08:45", 35.0, 75.0, 140.0, 36, "domestic"),
        Flight("PK113", "LHE", "MUX", "2025-02-15", "17:00", "18:00", 40.0, 85.0, 160.0, 36, "domestic"),     # Lahore - Multan (Punjab)
        Flight("PK114", "MUX", "LHE", "2025-02-16", "07:00", "08:00", 40.0, 85.0, 160.0, 36, "domestic"),
        Flight("PK115", "ISB", "SKT", "2025-02-17", "09:00", "09:45", 38.0, 80.0, 150.0, 36, "domestic"),     # Islamabad - Sialkot (Punjab)
        Flight("PK116", "SKT", "ISB", "2025-02-17", "14:00", "14:45", 38.0, 80.0, 150.0, 36, "domestic"),
    ]
    # ---- International flights (Pakistan to other countries) ----
    international = [
        Flight("PK201", "KHI", "DXB", "2025-02-15", "22:00", "01:30", 299.0, 599.0, 999.0, 48, "international"),   # Karachi - Dubai
        Flight("PK202", "DXB", "KHI", "2025-02-16", "09:00", "12:30", 299.0, 599.0, 999.0, 48, "international"),
        Flight("PK203", "LHE", "DXB", "2025-02-15", "20:00", "23:30", 279.0, 549.0, 949.0, 48, "international"),   # Lahore - Dubai
        Flight("PK204", "DXB", "LHE", "2025-02-16", "02:00", "05:30", 279.0, 549.0, 949.0, 48, "international"),
        Flight("PK205", "ISB", "LHR", "2025-02-16", "14:00", "19:00", 599.0, 1199.0, 2199.0, 48, "international"), # Islamabad - London
        Flight("PK206", "LHR", "ISB", "2025-02-17", "10:00", "23:00", 599.0, 1199.0, 2199.0, 48, "international"),
        Flight("PK207", "KHI", "IST", "2025-02-16", "01:00", "06:00", 349.0, 699.0, 1299.0, 48, "international"),  # Karachi - Istanbul
        Flight("PK208", "IST", "KHI", "2025-02-17", "14:00", "21:00", 349.0, 699.0, 1299.0, 48, "international"),
        Flight("PK209", "LHE", "KUL", "2025-02-17", "08:00", "14:30", 399.0, 799.0, 1499.0, 48, "international"),  # Lahore - Kuala Lumpur
        Flight("PK210", "KUL", "LHE", "2025-02-18", "16:00", "22:30", 399.0, 799.0, 1499.0, 48, "international"),
        Flight("PK211", "ISB", "PEK", "2025-02-17", "12:00", "19:00", 449.0, 899.0, 1699.0, 48, "international"),  # Islamabad - Beijing
        Flight("PK212", "PEK", "ISB", "2025-02-18", "08:00", "12:00", 449.0, 899.0, 1699.0, 48, "international"),
    ]

    all_flights = domestic + international
    for f in all_flights:
        flights[f.flight_id] = f
        seat_list = _make_seats(f.flight_id, economy_rows=5, business_rows=3, first_rows=2)
        for s in seat_list:
            seat_table.put(f.flight_id, s.seat_number, s)
        waitlists[f.flight_id] = Queue()
        graph.add_edge(f.origin, f.destination, f.flight_id, f.economy_price, f.date)

    # Pre-book a few seats for demo (domestic)
    seat_table.put("PK101", "6A", Seat("PK101", "6A", SeatClass.ECONOMY, 6, 0, True, "Ali Khan", "ali@example.com", "B1001"))
    seat_table.put("PK101", "6B", Seat("PK101", "6B", SeatClass.ECONOMY, 6, 1, True, "Sara Ahmed", "sara@example.com", "B1002"))
    seat_table.put("PK101", "1A", Seat("PK101", "1A", SeatClass.FIRST, 1, 0, True, "Hassan Raza", "hassan@example.com", "B1003"))


def next_booking_id() -> str:
    """Generate next booking ID."""
    n = booking_counter[0]
    booking_counter[0] += 1
    return f"B{n}"
