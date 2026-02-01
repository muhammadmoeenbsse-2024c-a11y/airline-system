"""
Custom data structures for the airline reservation system.
- HashTable: O(1) seat lookup by composite key (flight_id, seat_number)
- Queue: FIFO waitlist management
- Graph: Flight route mapping (cities as nodes, flights as edges)
"""

from .hash_table import HashTable
from .queue import Queue
from .graph import Graph

__all__ = ["HashTable", "Queue", "Graph"]
