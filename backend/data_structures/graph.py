"""
Graph for flight route mapping.
Nodes = city codes (e.g. JFK, LAX). Edges = direct flight routes with metadata.
Supports: BFS/DFS for connectivity, finding routes between cities.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Edge:
    """Directed edge: from_city -> to_city with flight_id and price."""
    to_city: str
    flight_id: str
    price: float
    date: str  # YYYY-MM-DD


class Graph:
    """
    Directed graph: adjacency list representation.
    graph[city] = list of Edge (outgoing flights from that city).
    """

    def __init__(self):
        self._adj: dict[str, list[Edge]] = defaultdict(list)
        self._cities: set[str] = set()

    def add_city(self, city: str) -> None:
        """Ensure city exists as a node."""
        self._cities.add(city)

    def add_edge(self, from_city: str, to_city: str, flight_id: str, price: float, date: str) -> None:
        """Add directed edge (flight route)."""
        self._cities.add(from_city)
        self._cities.add(to_city)
        self._adj[from_city].append(Edge(to_city=to_city, flight_id=flight_id, price=price, date=date))

    def get_outgoing_flights(self, from_city: str, to_city: str | None = None, date: str | None = None) -> list[Edge]:
        """
        Get edges from a city. Optionally filter by destination and/or date.
        """
        if from_city not in self._adj:
            return []
        edges = self._adj[from_city]
        if to_city is not None:
            edges = [e for e in edges if e.to_city == to_city]
        if date is not None:
            edges = [e for e in edges if e.date == date]
        return edges

    def get_all_cities(self) -> set[str]:
        return set(self._cities)

    def get_edges_from(self, city: str) -> list[Edge]:
        """All outgoing edges from city."""
        return list(self._adj.get(city, []))

    def has_route(self, from_city: str, to_city: str) -> bool:
        """BFS check if there is any path from from_city to to_city (any date)."""
        if from_city == to_city:
            return True
        visited = {from_city}
        queue = [from_city]
        while queue:
            cur = queue.pop(0)
            for e in self._adj.get(cur, []):
                if e.to_city == to_city:
                    return True
                if e.to_city not in visited:
                    visited.add(e.to_city)
                    queue.append(e.to_city)
        return False
