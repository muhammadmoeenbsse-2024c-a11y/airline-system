"""
Airline Reservation System - Flask application.
Run from project root: python app.py
Then open http://127.0.0.1:5000 — login or sign up first, then use the dashboard.
"""

import os
import sys
import hashlib
import secrets
from functools import wraps

# Ensure project root is on path when running: python app.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, render_template, redirect, url_for, session

from backend.data_structures import HashTable, Queue, Graph
from backend.sample_data import load_sample_data, next_booking_id
from backend.services import flight_service, booking_service

# In-memory data structures (DSA)
flights_store: dict = {}
seat_hash = HashTable(capacity=512)
route_graph = Graph()
waitlist_queues: dict[str, Queue] = {}

# In-memory user store: email -> {name, password_hash}
users_store: dict = {}

load_sample_data(flights_store, seat_hash, route_graph, waitlist_queues)

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


def _password_hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _require_login(f):
    """Decorator: redirect to home if not logged in."""
    @wraps(f)
    def wrapped(*args, **kwargs):
        if not session.get("user_email"):
            return redirect(url_for("home"))
        return f(*args, **kwargs)
    return wrapped


@app.route("/")
def home():
    """Login / Sign up page. If already logged in, redirect to dashboard."""
    if session.get("user_email"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/dashboard")
@_require_login
def dashboard():
    """Main app: search flights, book, cancel, seat map."""
    return render_template("index.html")


# ---------- Auth API ----------
@app.route("/api/signup", methods=["POST"])
def api_signup():
    """Register: name, email, password."""
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name or not email or not password:
        return jsonify({"success": False, "message": "Name, email and password are required."}), 400
    if len(password) < 4:
        return jsonify({"success": False, "message": "Password must be at least 4 characters."}), 400
    if email in users_store:
        return jsonify({"success": False, "message": "Email already registered. Please login."}), 400
    users_store[email] = {"name": name, "password_hash": _password_hash(password)}
    session["user_email"] = email
    session["user_name"] = name
    return jsonify({"success": True, "message": "Account created.", "user": {"email": email, "name": name}})


@app.route("/api/login", methods=["POST"])
def api_login():
    """Login: email, password."""
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required."}), 400
    user = users_store.get(email)
    if not user or user["password_hash"] != _password_hash(password):
        return jsonify({"success": False, "message": "Invalid email or password."}), 401
    session["user_email"] = email
    session["user_name"] = user["name"]
    return jsonify({"success": True, "message": "Logged in.", "user": {"email": email, "name": user["name"]}})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"success": True})


@app.route("/logout")
def logout_page():
    """GET /logout — clear session and redirect to home (for Logout link)."""
    session.clear()
    return redirect(url_for("home"))


@app.route("/api/me", methods=["GET"])
def api_me():
    """Current user (for frontend)."""
    if not session.get("user_email"):
        return jsonify({"user": None}), 200
    return jsonify({
        "user": {
            "email": session.get("user_email"),
            "name": session.get("user_name"),
        }
    }), 200


# ---------- API: Flight search (Graph + filters) ----------
@app.route("/api/flights", methods=["GET"])
def api_search_flights():
    """Search flights by destination, date, max_price, origin, flight_type."""
    destination = request.args.get("destination", "").strip() or None
    date = request.args.get("date", "").strip() or None
    origin = request.args.get("origin", "").strip() or None
    flight_type = request.args.get("flight_type", "").strip().lower() or None  # domestic | international
    try:
        max_price = float(request.args.get("max_price")) if request.args.get("max_price") else None
    except ValueError:
        max_price = None
    results = flight_service.search_flights(
        route_graph, flights_store,
        destination=destination, date=date, max_price=max_price, origin=origin,
    )
    if flight_type:
        results = [r for r in results if r.get("flight_type") == flight_type]
    return jsonify({"flights": results})


# ---------- API: Seat map (Hash-based lookup) ----------
@app.route("/api/flights/<flight_id>/seats", methods=["GET"])
def api_seat_map(flight_id):
    if flight_id not in flights_store:
        return jsonify({"error": "Flight not found"}), 404
    seats = flight_service.get_seat_map(seat_hash, flight_id)
    flight = flights_store[flight_id]
    available = flight_service.count_available(seat_hash, flight_id)
    return jsonify({
        "flight_id": flight_id,
        "flight": flight.to_dict(),
        "seats": seats,
        "available_count": available,
        "total_seats": flight.total_seats,
    })


# ---------- API: Book seat (or add to waitlist if full) ----------
@app.route("/api/book", methods=["POST"])
def api_book():
    data = request.get_json() or {}
    flight_id = (data.get("flight_id") or "").strip()
    seat_number = (data.get("seat_number") or "").strip()
    passenger_name = (data.get("passenger_name") or "").strip()
    passenger_email = (data.get("passenger_email") or "").strip()
    seat_class = (data.get("seat_class") or "economy").strip().lower()
    if not flight_id or not seat_number or not passenger_name or not passenger_email:
        return jsonify({"success": False, "message": "Missing flight_id, seat_number, passenger_name, or passenger_email."}), 400
    result = booking_service.book_seat(
        flight_id, seat_number, passenger_name, passenger_email, seat_class,
        flights_store, seat_hash, waitlist_queues, next_booking_id,
    )
    return jsonify(result)


# ---------- API: Cancel booking ----------
@app.route("/api/cancel", methods=["POST"])
def api_cancel():
    data = request.get_json() or {}
    flight_id = (data.get("flight_id") or "").strip()
    booking_id = (data.get("booking_id") or "").strip()
    seat_number = (data.get("seat_number") or "").strip() or None
    if not flight_id or not booking_id:
        return jsonify({"success": False, "message": "Missing flight_id or booking_id."}), 400
    result = booking_service.cancel_booking(
        flight_id, seat_number, booking_id,
        flights_store, seat_hash, waitlist_queues,
    )
    return jsonify(result)


# ---------- API: Waitlist ----------
@app.route("/api/flights/<flight_id>/waitlist", methods=["GET"])
def api_waitlist(flight_id):
    entries = booking_service.get_waitlist(flight_id, waitlist_queues)
    return jsonify({"flight_id": flight_id, "waitlist": entries})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
