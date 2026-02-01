# Airline Reservation System

A full **Airline Reservation System** that demonstrates **Data Structures & Algorithms**: **Hashing** for fast seat lookup, **Queue** for waitlist management, and **Graph** for flight route mapping. Built with Python (Flask) and a simple web interface.

## Objective

Book and manage flight seats efficiently with real-time updates, waitlist handling, and seat map visualization.

## Data Structures Used

| Structure | Use Case | Location |
|-----------|----------|----------|
| **Hash Table** | O(1) seat lookup by `(flight_id, seat_number)` | `backend/data_structures/hash_table.py` |
| **Queue** | FIFO waitlist: first-come-first-served when a seat is freed | `backend/data_structures/queue.py` |
| **Graph** | Flight route mapping (cities = nodes, flights = edges); search by origin/destination/date | `backend/data_structures/graph.py` |

## Features

- **Flight search** by destination, date, and max price (graph-based route lookup).
- **Seat booking** and **cancellation** with real-time seat map updates.
- **Waitlist queue**: when a flight is full, passengers are added to a FIFO queue; when someone cancels, the first in queue gets the seat.
- **Seat map visualization** with hash-based seat lookup (available vs booked, by class).

## Edge Cases Handled

- **Full flight**: booking request adds the passenger to the waitlist instead of failing.
- **Seat already booked**: same as full flight → waitlist.
- **Overbooking**: prevented by only allowing bookings up to `total_seats`; excess go to waitlist.
- **Cancel then reassign**: on cancel, the freed seat is offered to the first person in the waitlist queue.

## Requirements

- Python 3.8+
- Flask (see `requirements.txt`)

## How to Run

1. **Clone or open** the project folder and open a terminal in the **project root** (where `app.py` and `backend/` live).

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application** (from project root):
   ```bash
   python app.py
   ```
   On Windows PowerShell, use separate commands or `;` instead of `&&`.

5. **Open in browser:**  
   Go to **http://127.0.0.1:5000**

## Sample Dataset

The app loads sample data on startup:

- **Flights:** FL001–FL008 (e.g. JFK↔LAX, JFK↔ORD, JFK↔MIA, LAX↔ORD).
- **Dates:** 2025-02-15, 2025-02-16, 2025-02-17.
- **Seats:** First, Business, Economy with a typical row layout.
- **Pre-booked seats:** FL001 has 6A, 6B, and 1A already booked for demo.

You can search (e.g. Origin: JFK, Destination: LAX, Date: 2025-02-15), click a flight to see the seat map, book/cancel seats, and view the waitlist.

## Project Structure

```
├── app.py                    # Flask app & API routes
├── requirements.txt
├── README.md
├── backend/
│   ├── data_structures/      # DSA implementations
│   │   ├── hash_table.py     # Seat lookup
│   │   ├── queue.py         # Waitlist
│   │   └── graph.py         # Route graph
│   ├── models/              # Flight, Seat, Booking
│   ├── services/             # Flight search, booking, cancel
│   └── sample_data.py        # Sample flights & seats
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## API Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/flights?origin=&destination=&date=&max_price=` | Search flights |
| GET | `/api/flights/<flight_id>/seats` | Seat map (hash-based) |
| POST | `/api/book` | Book seat (JSON: flight_id, seat_number, passenger_name, passenger_email, seat_class) |
| POST | `/api/cancel` | Cancel booking (JSON: flight_id, booking_id, seat_number?) |
| GET | `/api/flights/<flight_id>/waitlist` | Get waitlist for flight |

## Academic Use

This project is suitable for academic submission: it uses the required data structures explicitly, includes comments and docstrings, handles edge cases, and provides a runnable web UI with sample data. All flight and booking data is stored in **in-memory** structures (hash table, queues, graph).
