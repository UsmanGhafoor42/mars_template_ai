from __future__ import annotations

import random
from typing import List, Optional, TYPE_CHECKING

from controller.config import Config
from model.agent import Agent
from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class GalactusProjection(Agent):
    """Galactus' projection - a slow-moving destruction zone that consumes everything in its path."""

    def __init__(self, location: Location):
        """
        Initialize Galactus' projection.

        Args:
            location (Location): The projection's starting location.
        """
        super().__init__(location)
        self.__movement_counter = 0
        self.__movement_delay = Config.galactus_movement_delay
        self.__destruction_radius = Config.galactus_destruction_radius
        self.__target_location = None
        self.__has_reached_franklin = False

    def get_movement_counter(self) -> int:
        """Get the current movement counter."""
        return self.__movement_counter

    def get_movement_delay(self) -> int:
        """Get the movement delay between moves."""
        return self.__movement_delay

    def get_destruction_radius(self) -> int:
        """Get the destruction radius."""
        return self.__destruction_radius

    def has_reached_franklin(self) -> bool:
        """Check if Galactus has reached Franklin's location."""
        return self.__has_reached_franklin

    def find_largest_bridge_cluster(self, environment: Environment) -> Optional[Location]:
        """
        Find the location with the largest cluster of active bridges.

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: The location with the largest bridge cluster, or None if no bridges exist.
        """
        bridge_locations = environment.get_bridge_locations()
        if not bridge_locations:
            return None

        # Find the location with the most bridges nearby
        best_location = None
        max_bridge_count = 0

        for bridge_location in bridge_locations:
            nearby_bridges = 0
            for other_bridge in bridge_locations:
                if environment.get_distance(bridge_location, other_bridge) <= 3:
                    nearby_bridges += 1

            if nearby_bridges > max_bridge_count:
                max_bridge_count = nearby_bridges
                best_location = bridge_location

        return best_location

    def find_franklin_location(self, environment: Environment) -> Optional[Location]:
        """
        Find Franklin Richards' location (represented as Future Foundation HQ).

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: Franklin's location, or None if not found.
        """
        return environment.get_future_foundation_hq()

    def set_target(self, target_location: Location) -> None:
        """
        Set the target location for Galactus to move towards.

        Args:
            target_location (Location): The target location.
        """
        self.__target_location = target_location

    def destroy_cells_in_radius(self, environment: Environment) -> None:
        """
        Destroy all cells within the destruction radius.

        Args:
            environment (Environment): The environment to destroy cells in.
        """
        current_location = self.get_location()
        cells_to_destroy = environment.get_locations_in_radius(current_location, self.__destruction_radius)
        
        for location in cells_to_destroy:
            agent = environment.get_agent(location)
            if agent:
                # Check if it's Franklin (Future Foundation HQ)
                if location == environment.get_future_foundation_hq():
                    self.__has_reached_franklin = True
                
                # Remove the agent
                environment.set_agent(None, location)

    def move_towards_target(self, environment: Environment, target: Location) -> bool:
        """
        Move towards a target location.

        Args:
            environment (Environment): The environment to move in.
            target (Location): The target location.

        Returns:
            bool: True if movement was successful, False otherwise.
        """
        current_location = self.get_location()
        if environment.get_distance(current_location, target) <= 1:
            return True

        # Simple pathfinding towards target
        dx = target.get_x() - current_location.get_x()
        dy = target.get_y() - current_location.get_y()

        # Handle wrapping
        if abs(dx) > environment.get_width() // 2:
            dx = dx - environment.get_width() if dx > 0 else dx + environment.get_width()
        if abs(dy) > environment.get_height() // 2:
            dy = dy - environment.get_height() if dy > 0 else dy + environment.get_height()

        # Move one step towards target
        new_x = (current_location.get_x() + (1 if dx > 0 else -1 if dx < 0 else 0)) % environment.get_width()
        new_y = (current_location.get_y() + (1 if dy > 0 else -1 if dy < 0 else 0)) % environment.get_height()
        
        new_location = Location(new_x, new_y)
        
        # Clear current location
        environment.set_agent(None, current_location)
        
        # Set new location
        self.set_location(new_location)
        environment.set_agent(self, new_location)
        
        return True

    def act(self, environment: Environment) -> None:
        """
        Perform Galactus' action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        self.__movement_counter += 1
        
        # Only move every few turns
        if self.__movement_counter < self.__movement_delay:
            return
        
        self.__movement_counter = 0

        # Determine target: prioritize Franklin, then largest bridge cluster
        franklin_location = self.find_franklin_location(environment)
        if franklin_location:
            self.set_target(franklin_location)
        else:
            bridge_cluster = self.find_largest_bridge_cluster(environment)
            if bridge_cluster:
                self.set_target(bridge_cluster)
            else:
                # No specific target, move randomly
                adjacent_locations = environment.get_free_adjacent_locations(self.get_location())
                if adjacent_locations:
                    new_location = random.choice(adjacent_locations)
                    current_location = self.get_location()
                    
                    # Clear current location
                    environment.set_agent(None, current_location)
                    
                    # Set new location
                    self.set_location(new_location)
                    environment.set_agent(self, new_location)

        # Move towards target if set
        if self.__target_location:
            self.move_towards_target(environment, self.__target_location)

        # Destroy everything in the destruction radius
        self.destroy_cells_in_radius(environment)

    def __str__(self) -> str:
        """Return string representation of Galactus."""
        target_info = f" -> {self.__target_location}" if self.__target_location else " -> Random"
        return f"GalactusProjection at {self.get_location()}{target_info}"


class FranklinRichards(Agent):
    """Franklin Richards - The key to Galactus' survival, must be protected."""

    def __init__(self, location: Location):
        """
        Initialize Franklin Richards.

        Args:
            location (Location): Franklin's location (Future Foundation HQ).
        """
        super().__init__(location)
        self.__is_captured = False
        self.__protection_level = 100

    def is_captured(self) -> bool:
        """Check if Franklin has been captured."""
        return self.__is_captured

    def get_protection_level(self) -> int:
        """Get Franklin's current protection level."""
        return self.__protection_level

    def reduce_protection(self, amount: int) -> None:
        """
        Reduce Franklin's protection level.

        Args:
            amount (int): Amount of protection to reduce.
        """
        self.__protection_level = max(0, self.__protection_level - amount)
        
        if self.__protection_level <= 0:
            self.__is_captured = True

    def increase_protection(self, amount: int) -> None:
        """
        Increase Franklin's protection level.

        Args:
            amount (int): Amount of protection to increase.
        """
        self.__protection_level = min(100, self.__protection_level + amount)

    def act(self, environment: Environment) -> None:
        """
        Perform Franklin's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        # Franklin doesn't act autonomously, he's protected by the heroes
        # Check if Galactus is nearby
        current_location = self.get_location()
        nearby_locations = environment.get_locations_in_radius(current_location, 2)
        
        for location in nearby_locations:
            agent = environment.get_agent(location)
            if agent and agent.__class__.__name__ == 'GalactusProjection':
                # Galactus is nearby, reduce protection
                self.reduce_protection(10)

    def __str__(self) -> str:
        """Return string representation of Franklin."""
        status = "Captured" if self.__is_captured else f"Protected ({self.__protection_level}%)"
        return f"FranklinRichards at {self.get_location()} - {status}"
