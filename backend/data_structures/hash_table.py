"""
Hash Table implementation for O(1) seat lookup.
Key: composite (flight_id, seat_number) -> Value: Seat object
Uses chaining for collision resolution.
"""


class HashTable:
    """
    Hash table with string keys. For seat lookup we use keys like "FL001_12A".
    Provides average O(1) insert, lookup, and delete.
    """

    def __init__(self, capacity: int = 128):
        self.capacity = capacity
        self.size = 0
        self._buckets = [[] for _ in range(capacity)]

    def _hash(self, key: str) -> int:
        """Polynomial rolling hash for string key."""
        p, m = 31, self.capacity
        h = 0
        for c in key:
            h = (h * p + ord(c)) % m
        return h % self.capacity

    def _key(self, flight_id: str, seat_number: str) -> str:
        """Composite key for flight_id + seat_number."""
        return f"{flight_id}_{seat_number}"

    def put(self, flight_id: str, seat_number: str, value: object) -> None:
        """Insert or update entry. Key = (flight_id, seat_number)."""
        key = self._key(flight_id, seat_number)
        idx = self._hash(key)
        for i, (k, v) in enumerate(self._buckets[idx]):
            if k == key:
                self._buckets[idx][i] = (key, value)
                return
        self._buckets[idx].append((key, value))
        self.size += 1

    def get(self, flight_id: str, seat_number: str) -> object | None:
        """Get value by flight_id and seat_number. O(1) average."""
        key = self._key(flight_id, seat_number)
        idx = self._hash(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        return None

    def delete(self, flight_id: str, seat_number: str) -> bool:
        """Remove entry. Returns True if removed."""
        key = self._key(flight_id, seat_number)
        idx = self._hash(key)
        for i, (k, v) in enumerate(self._buckets[idx]):
            if k == key:
                self._buckets[idx].pop(i)
                self.size -= 1
                return True
        return False

    def get_all_for_flight(self, flight_id: str) -> list:
        """Return all seat entries for a flight (for seat map)."""
        result = []
        for bucket in self._buckets:
            for k, v in bucket:
                if k.startswith(flight_id + "_"):
                    result.append(v)
        return result

    def __len__(self) -> int:
        return self.size
