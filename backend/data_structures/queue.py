"""
FIFO Queue for waitlist management.
When a flight is full, passengers are added to the waitlist queue.
When a seat is cancelled, the first person in the queue gets the seat.
"""

from collections import deque
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class WaitlistEntry:
    """Single entry in the waitlist: passenger info + flight_id."""
    passenger_name: str
    passenger_email: str
    flight_id: str
    requested_seat_class: str  # economy, business, first


class Queue:
    """
    FIFO Queue implemented using deque for O(1) enqueue/dequeue.
    Used for waitlist: first-come-first-served when seats become available.
    """

    def __init__(self):
        self._items: deque = deque()

    def enqueue(self, item: Any) -> None:
        """Add to rear. O(1)."""
        self._items.append(item)

    def dequeue(self) -> Optional[Any]:
        """Remove from front. O(1). Returns None if empty."""
        if self.is_empty():
            return None
        return self._items.popleft()

    def peek(self) -> Optional[Any]:
        """View front without removing. O(1)."""
        if self.is_empty():
            return None
        return self._items[0]

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def __len__(self) -> int:
        return len(self._items)

    def to_list(self) -> list:
        """Return all items as list (for display). Order: front to rear."""
        return list(self._items)
