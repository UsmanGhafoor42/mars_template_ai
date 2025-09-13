from __future__ import annotations

import heapq
from typing import List, Optional, Set, Tuple, TYPE_CHECKING

from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class PathfindingNode:
    """Node for A* pathfinding algorithm."""

    def __init__(self, location: Location, g_cost: float = 0, h_cost: float = 0, parent: Optional['PathfindingNode'] = None):
        """
        Initialize a pathfinding node.

        Args:
            location (Location): The location of this node.
            g_cost (float): The cost from start to this node.
            h_cost (float): The heuristic cost from this node to goal.
            parent (Optional[PathfindingNode]): The parent node.
        """
        self.location = location
        self.g_cost = g_cost
        self.h_cost = h_cost
        self.parent = parent

    @property
    def f_cost(self) -> float:
        """Get the total cost (g + h)."""
        return self.g_cost + self.h_cost

    def __lt__(self, other: 'PathfindingNode') -> bool:
        """Compare nodes for priority queue."""
        return self.f_cost < other.f_cost

    def __eq__(self, other: object) -> bool:
        """Check if nodes are equal."""
        if not isinstance(other, PathfindingNode):
            return False
        return self.location == other.location

    def __hash__(self) -> int:
        """Get hash of the node."""
        return hash(self.location)


class AStarPathfinder:
    """A* pathfinding algorithm implementation."""

    def __init__(self, environment: Environment):
        """
        Initialize the A* pathfinder.

        Args:
            environment (Environment): The environment to pathfind in.
        """
        self.environment = environment

    def find_path(self, start: Location, goal: Location, avoid_agents: bool = True) -> Optional[List[Location]]:
        """
        Find a path from start to goal using A* algorithm.

        Args:
            start (Location): The starting location.
            goal (Location): The goal location.
            avoid_agents (bool): Whether to avoid other agents.

        Returns:
            Optional[List[Location]]: The path as a list of locations, or None if no path found.
        """
        if start == goal:
            return [start]

        # Initialize open and closed sets
        open_set: List[PathfindingNode] = []
        closed_set: Set[Location] = set()

        # Create start node
        start_node = PathfindingNode(start, 0, self._heuristic(start, goal))
        heapq.heappush(open_set, start_node)

        while open_set:
            # Get node with lowest f_cost
            current_node = heapq.heappop(open_set)
            current_location = current_node.location

            # Check if we've reached the goal
            if current_location == goal:
                return self._reconstruct_path(current_node)

            # Add current location to closed set
            closed_set.add(current_location)

            # Check all adjacent locations
            for adjacent_location in self.environment.get_adjacent_locations(current_location):
                if adjacent_location in closed_set:
                    continue

                # Check if location is blocked by an agent
                if avoid_agents and self.environment.get_agent(adjacent_location) is not None:
                    continue

                # Calculate costs
                g_cost = current_node.g_cost + 1
                h_cost = self._heuristic(adjacent_location, goal)

                # Check if this location is already in open set
                existing_node = None
                for node in open_set:
                    if node.location == adjacent_location:
                        existing_node = node
                        break

                if existing_node:
                    # Update if this path is better
                    if g_cost < existing_node.g_cost:
                        existing_node.g_cost = g_cost
                        existing_node.parent = current_node
                        heapq.heapify(open_set)
                else:
                    # Create new node
                    new_node = PathfindingNode(adjacent_location, g_cost, h_cost, current_node)
                    heapq.heappush(open_set, new_node)

        # No path found
        return None

    def _heuristic(self, location1: Location, location2: Location) -> float:
        """
        Calculate heuristic distance between two locations.

        Args:
            location1 (Location): First location.
            location2 (Location): Second location.

        Returns:
            float: Heuristic distance.
        """
        return self.environment.get_distance(location1, location2)

    def _reconstruct_path(self, goal_node: PathfindingNode) -> List[Location]:
        """
        Reconstruct the path from the goal node.

        Args:
            goal_node (PathfindingNode): The goal node.

        Returns:
            List[Location]: The path as a list of locations.
        """
        path = []
        current_node = goal_node

        while current_node:
            path.append(current_node.location)
            current_node = current_node.parent

        path.reverse()
        return path

    def find_path_avoiding_threats(self, start: Location, goal: Location, threat_types: List[str]) -> Optional[List[Location]]:
        """
        Find a path avoiding specific threat types.

        Args:
            start (Location): The starting location.
            goal (Location): The goal location.
            threat_types (List[str]): List of agent types to avoid.

        Returns:
            Optional[List[Location]]: The path avoiding threats, or None if no path found.
        """
        if start == goal:
            return [start]

        # Initialize open and closed sets
        open_set: List[PathfindingNode] = []
        closed_set: Set[Location] = set()

        # Create start node
        start_node = PathfindingNode(start, 0, self._heuristic(start, goal))
        heapq.heappush(open_set, start_node)

        while open_set:
            # Get node with lowest f_cost
            current_node = heapq.heappop(open_set)
            current_location = current_node.location

            # Check if we've reached the goal
            if current_location == goal:
                return self._reconstruct_path(current_node)

            # Add current location to closed set
            closed_set.add(current_location)

            # Check all adjacent locations
            for adjacent_location in self.environment.get_adjacent_locations(current_location):
                if adjacent_location in closed_set:
                    continue

                # Check if location is blocked by a threat
                agent = self.environment.get_agent(adjacent_location)
                if agent and agent.__class__.__name__ in threat_types:
                    continue

                # Calculate costs
                g_cost = current_node.g_cost + 1
                h_cost = self._heuristic(adjacent_location, goal)

                # Check if this location is already in open set
                existing_node = None
                for node in open_set:
                    if node.location == adjacent_location:
                        existing_node = node
                        break

                if existing_node:
                    # Update if this path is better
                    if g_cost < existing_node.g_cost:
                        existing_node.g_cost = g_cost
                        existing_node.parent = current_node
                        heapq.heapify(open_set)
                else:
                    # Create new node
                    new_node = PathfindingNode(adjacent_location, g_cost, h_cost, current_node)
                    heapq.heappush(open_set, new_node)

        # No path found
        return None

    def find_safe_location(self, start: Location, threat_types: List[str], max_distance: int = 5) -> Optional[Location]:
        """
        Find a safe location away from threats.

        Args:
            start (Location): The starting location.
            threat_types (List[str]): List of threat types to avoid.
            max_distance (int): Maximum distance to search.

        Returns:
            Optional[Location]: A safe location, or None if none found.
        """
        # Get all locations within max_distance
        nearby_locations = self.environment.get_locations_in_radius(start, max_distance)
        
        # Filter out locations with threats
        safe_locations = []
        for location in nearby_locations:
            agent = self.environment.get_agent(location)
            if agent is None or agent.__class__.__name__ not in threat_types:
                safe_locations.append(location)

        if not safe_locations:
            return None

        # Return the location farthest from threats
        best_location = None
        max_threat_distance = 0

        for location in safe_locations:
            min_threat_distance = float('inf')
            
            # Find minimum distance to any threat
            for y in range(self.environment.get_height()):
                for x in range(self.environment.get_width()):
                    threat_location = Location(x, y)
                    threat_agent = self.environment.get_agent(threat_location)
                    if threat_agent and threat_agent.__class__.__name__ in threat_types:
                        distance = self.environment.get_distance(location, threat_location)
                        min_threat_distance = min(min_threat_distance, distance)

            if min_threat_distance > max_threat_distance:
                max_threat_distance = min_threat_distance
                best_location = location

        return best_location


class StrategicDecisionMaker:
    """Strategic decision making system for agents."""

    def __init__(self, environment: Environment):
        """
        Initialize the strategic decision maker.

        Args:
            environment (Environment): The environment to make decisions in.
        """
        self.environment = environment
        self.pathfinder = AStarPathfinder(environment)

    def evaluate_threat_level(self, location: Location) -> int:
        """
        Evaluate the threat level at a given location.

        Args:
            location (Location): The location to evaluate.

        Returns:
            int: Threat level from 0 (safe) to 10 (extremely dangerous).
        """
        threat_level = 0
        
        # Check for nearby threats
        nearby_locations = self.environment.get_locations_in_radius(location, 3)
        for nearby_location in nearby_locations:
            agent = self.environment.get_agent(nearby_location)
            if agent:
                agent_type = agent.__class__.__name__
                if agent_type == 'SilverSurfer':
                    threat_level += 3
                elif agent_type == 'GalactusProjection':
                    threat_level += 5

        return min(threat_level, 10)

    def find_best_action(self, agent_location: Location, agent_type: str) -> Optional[Location]:
        """
        Find the best action for an agent based on strategic analysis.

        Args:
            agent_location (Location): The agent's current location.
            agent_type (str): The type of agent.

        Returns:
            Optional[Location]: The best location to move to, or None if no action needed.
        """
        if agent_type in ['ReedRichards', 'SueStorm', 'JohnnyStorm', 'BenGrimm']:
            return self._hero_strategy(agent_location, agent_type)
        elif agent_type == 'SilverSurfer':
            return self._surfer_strategy(agent_location)
        elif agent_type == 'GalactusProjection':
            return self._galactus_strategy(agent_location)
        
        return None

    def _hero_strategy(self, location: Location, hero_type: str) -> Optional[Location]:
        """Strategic decision for heroes."""
        # Find nearest bridge
        nearest_bridge = self._find_nearest_bridge(location)
        if nearest_bridge:
            # Check if bridge needs protection
            threat_level = self.evaluate_threat_level(nearest_bridge)
            if threat_level > 0:
                # Move towards bridge to protect it
                path = self.pathfinder.find_path(location, nearest_bridge)
                if path and len(path) > 1:
                    return path[1]  # Next step in path

        # Find nearest threat
        nearest_threat = self._find_nearest_threat(location)
        if nearest_threat:
            # Move towards threat to engage
            path = self.pathfinder.find_path(location, nearest_threat)
            if path and len(path) > 1:
                return path[1]  # Next step in path

        return None

    def _surfer_strategy(self, location: Location) -> Optional[Location]:
        """Strategic decision for Silver Surfer."""
        # Find nearest unprotected bridge
        nearest_bridge = self._find_nearest_bridge(location)
        if nearest_bridge:
            # Check if bridge is protected
            threat_level = self.evaluate_threat_level(nearest_bridge)
            if threat_level == 0:  # No heroes nearby
                path = self.pathfinder.find_path(location, nearest_bridge)
                if path and len(path) > 1:
                    return path[1]  # Next step in path

        return None

    def _galactus_strategy(self, location: Location) -> Optional[Location]:
        """Strategic decision for Galactus."""
        # Prioritize Franklin's location
        franklin_location = self.environment.get_future_foundation_hq()
        if franklin_location:
            path = self.pathfinder.find_path(location, franklin_location)
            if path and len(path) > 1:
                return path[1]  # Next step in path

        # Otherwise target largest bridge cluster
        bridge_cluster = self._find_largest_bridge_cluster()
        if bridge_cluster:
            path = self.pathfinder.find_path(location, bridge_cluster)
            if path and len(path) > 1:
                return path[1]  # Next step in path

        return None

    def _find_nearest_bridge(self, location: Location) -> Optional[Location]:
        """Find the nearest bridge."""
        bridge_locations = self.environment.get_bridge_locations()
        if not bridge_locations:
            return None

        nearest_bridge = None
        min_distance = float('inf')

        for bridge_location in bridge_locations:
            distance = self.environment.get_distance(location, bridge_location)
            if distance < min_distance:
                min_distance = distance
                nearest_bridge = bridge_location

        return nearest_bridge

    def _find_nearest_threat(self, location: Location) -> Optional[Location]:
        """Find the nearest threat."""
        threats = []
        for y in range(self.environment.get_height()):
            for x in range(self.environment.get_width()):
                threat_location = Location(x, y)
                agent = self.environment.get_agent(threat_location)
                if agent and agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection']:
                    threats.append(threat_location)

        if not threats:
            return None

        nearest_threat = None
        min_distance = float('inf')

        for threat_location in threats:
            distance = self.environment.get_distance(location, threat_location)
            if distance < min_distance:
                min_distance = distance
                nearest_threat = threat_location

        return nearest_threat

    def _find_largest_bridge_cluster(self) -> Optional[Location]:
        """Find the largest bridge cluster."""
        bridge_locations = self.environment.get_bridge_locations()
        if not bridge_locations:
            return None

        best_location = None
        max_bridge_count = 0

        for bridge_location in bridge_locations:
            nearby_bridges = 0
            for other_bridge in bridge_locations:
                if self.environment.get_distance(bridge_location, other_bridge) <= 3:
                    nearby_bridges += 1

            if nearby_bridges > max_bridge_count:
                max_bridge_count = nearby_bridges
                best_location = bridge_location

        return best_location
