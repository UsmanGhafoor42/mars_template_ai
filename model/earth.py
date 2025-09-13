from __future__ import annotations

from typing import List, Optional, TYPE_CHECKING

from controller.config import Config
from model.environment import Environment
from model.location import Location

if TYPE_CHECKING:
    from model.agent import Agent


class Earth(Environment):
    """Represents Earth as a 2D grid environment for the defense simulation."""

    def __init__(self):
        """
        Initialise the Earth environment.

        Initialises a grid with dimensions based on the world size specified in the Config module.
        The grid wraps around at edges to simulate global continuity.
        """
        super().__init__()
        self.__grid: List[List[Optional[Agent, None]]] = [
            [None for _ in range(self.get_width())] for _ in range(self.get_height())
        ]
        self.__bridge_locations: List[Location] = []
        self.__future_foundation_hq: Optional[Location] = None

    def clear(self) -> None:
        """Clears all agents from the grid."""
        self.__grid = [[None for _ in range(Config.world_size)] for _ in range(Config.world_size)]
        self.__bridge_locations.clear()
        self.__future_foundation_hq = None

    def get_agent(self, location: Location) -> Optional[Agent, None]:
        """
        Returns the agent at a given location, or None if location is None.

        Args:
            location (Location): The location to retrieve the agent from.

        Returns:
            Optional[Agent, None]: The agent at the specified location, or None if the location is outside the grid.
        """
        if location:
            wrapped_x = location.get_x() % Config.world_size
            wrapped_y = location.get_y() % Config.world_size
            return self.__grid[wrapped_y][wrapped_x]

        return None

    def get_adjacent_locations(self, location: Location) -> List[Location]:
        """
        Returns a list of adjacent positions on the grid, wrapping around the edges if necessary.

        Args:
            location (Location): The location to find adjacent positions for.

        Returns:
            List[Location]: A list of adjacent positions.
        """
        directions = [(-1, -1), (0, -1), (1, -1),
                      (-1, 0), (1, 0),
                      (-1, 1), (0, 1), (1, 1)]
        x, y = location.get_x(), location.get_y()
        return [Location((x + dx) % self.get_width(), (y + dy) % self.get_height()) for dx, dy in
                directions]

    def get_free_adjacent_locations(self, location: Location) -> List[Location]:
        """
        Returns a list of free adjacent positions on the grid, wrapping around the edges if necessary.

        Args:
            location (Location): The location to find free adjacent positions for.

        Returns:
            List[Location]: A list of free adjacent positions.
        """
        adjacent_locations = self.get_adjacent_locations(location)
        free_locations = []
        for adjacent_location in adjacent_locations:
            if self.get_agent(adjacent_location) is None:
                free_locations.append(adjacent_location)
        return free_locations

    def set_agent(self, agent: Optional[Agent, None], location: Location) -> None:
        """
        Places an agent at a specific location, wrapping around the grid edges if necessary.

        Args:
            agent (Agent): The agent to be placed.
            location (Location): The location where the agent should be placed.
        """
        if location:
            wrapped_x = location.get_x() % Config.world_size
            wrapped_y = location.get_y() % Config.world_size
            self.__grid[wrapped_y][wrapped_x] = agent

    def add_bridge_location(self, location: Location) -> None:
        """
        Add a bridge location to the environment.

        Args:
            location (Location): The location of the bridge.
        """
        if location not in self.__bridge_locations:
            self.__bridge_locations.append(location)

    def get_bridge_locations(self) -> List[Location]:
        """
        Get all bridge locations.

        Returns:
            List[Location]: List of all bridge locations.
        """
        return self.__bridge_locations.copy()

    def remove_bridge_location(self, location: Location) -> None:
        """
        Remove a bridge location from the environment.

        Args:
            location (Location): The location of the bridge to remove.
        """
        if location in self.__bridge_locations:
            self.__bridge_locations.remove(location)

    def set_future_foundation_hq(self, location: Location) -> None:
        """
        Set the location of the Future Foundation Headquarters.

        Args:
            location (Location): The location of the HQ.
        """
        self.__future_foundation_hq = location

    def get_future_foundation_hq(self) -> Optional[Location]:
        """
        Get the location of the Future Foundation Headquarters.

        Returns:
            Optional[Location]: The location of the HQ, or None if not set.
        """
        return self.__future_foundation_hq

    def get_distance(self, location1: Location, location2: Location) -> int:
        """
        Calculate the Manhattan distance between two locations, accounting for wrapping.

        Args:
            location1 (Location): First location.
            location2 (Location): Second location.

        Returns:
            int: Manhattan distance between the locations.
        """
        x1, y1 = location1.get_x(), location1.get_y()
        x2, y2 = location2.get_x(), location2.get_y()
        
        # Calculate distance accounting for wrapping
        dx = min(abs(x2 - x1), Config.world_size - abs(x2 - x1))
        dy = min(abs(y2 - y1), Config.world_size - abs(y2 - y1))
        
        return dx + dy

    def get_locations_in_radius(self, center: Location, radius: int) -> List[Location]:
        """
        Get all locations within a given radius of a center point.

        Args:
            center (Location): The center location.
            radius (int): The radius to search within.

        Returns:
            List[Location]: List of locations within the radius.
        """
        locations = []
        center_x, center_y = center.get_x(), center.get_y()
        
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if abs(dx) + abs(dy) <= radius:
                    x = (center_x + dx) % Config.world_size
                    y = (center_y + dy) % Config.world_size
                    locations.append(Location(x, y))
        
        return locations

    def is_location_safe(self, location: Location) -> bool:
        """
        Check if a location is safe (not near threats).

        Args:
            location (Location): The location to check.

        Returns:
            bool: True if the location is safe, False otherwise.
        """
        # Check if location is near Future Foundation HQ (safe zone)
        if self.__future_foundation_hq:
            if self.get_distance(location, self.__future_foundation_hq) <= 2:
                return True
        
        # Check for nearby threats (Silver Surfer, Galactus)
        nearby_agents = self.get_locations_in_radius(location, 2)
        for nearby_location in nearby_agents:
            agent = self.get_agent(nearby_location)
            if agent:
                agent_type = agent.__class__.__name__
                if agent_type in ['SilverSurfer', 'GalactusProjection']:
                    return False
        
        return True
