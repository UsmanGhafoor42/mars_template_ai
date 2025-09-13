from __future__ import annotations

from typing import TYPE_CHECKING

from controller.config import Config
from model.agent import Agent
from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class TeleportationBridge(Agent):
    """Represents a teleportation bridge construction site."""

    def __init__(self, location: Location):
        """
        Initialize a teleportation bridge.

        Args:
            location (Location): The location of the bridge.
        """
        super().__init__(location)
        self.__construction_progress = 0
        self.__max_construction = Config.bridge_construction_time
        self.__damage = 0
        self.__max_damage = Config.bridge_damage_threshold
        self.__is_operational = False
        self.__is_destroyed = False

    def get_construction_progress(self) -> int:
        """Get the current construction progress."""
        return self.__construction_progress

    def get_max_construction(self) -> int:
        """Get the maximum construction required."""
        return self.__max_construction

    def get_construction_percentage(self) -> float:
        """Get construction progress as a percentage."""
        return (self.__construction_progress / self.__max_construction) * 100

    def get_damage(self) -> int:
        """Get the current damage level."""
        return self.__damage

    def get_max_damage(self) -> int:
        """Get the maximum damage before destruction."""
        return self.__max_damage

    def get_damage_percentage(self) -> float:
        """Get damage as a percentage."""
        return (self.__damage / self.__max_damage) * 100

    def is_operational(self) -> bool:
        """Check if the bridge is operational."""
        return self.__is_operational and not self.__is_destroyed

    def is_destroyed(self) -> bool:
        """Check if the bridge is destroyed."""
        return self.__is_destroyed

    def is_under_construction(self) -> bool:
        """Check if the bridge is still under construction."""
        return self.__construction_progress < self.__max_construction and not self.__is_destroyed

    def advance_construction(self, amount: int = 1) -> None:
        """
        Advance the construction progress.

        Args:
            amount (int): Amount of construction progress to add.
        """
        if not self.__is_destroyed:
            self.__construction_progress = min(self.__construction_progress + amount, self.__max_construction)
            
            if self.__construction_progress >= self.__max_construction:
                self.__is_operational = True

    def repair(self, amount: int) -> None:
        """
        Repair damage to the bridge.

        Args:
            amount (int): Amount of damage to repair.
        """
        if not self.__is_destroyed:
            self.__damage = max(0, self.__damage - amount)

    def take_damage(self, amount: int) -> None:
        """
        Take damage from attacks.

        Args:
            amount (int): Amount of damage to take.
        """
        self.__damage += amount
        
        if self.__damage >= self.__max_damage:
            self.__is_destroyed = True
            self.__is_operational = False

    def get_status(self) -> str:
        """
        Get the current status of the bridge.

        Returns:
            str: Status description.
        """
        if self.__is_destroyed:
            return "Destroyed"
        elif self.__is_operational:
            return "Operational"
        elif self.is_under_construction():
            return f"Under Construction ({self.get_construction_percentage():.1f}%)"
        else:
            return "Damaged"

    def act(self, environment: Environment) -> None:
        """
        Perform the bridge's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        # Bridges don't act autonomously, they respond to external actions
        pass

    def __str__(self) -> str:
        """Return string representation of the bridge."""
        return f"TeleportationBridge at {self.get_location()} - {self.get_status()}"


class BridgeConstructionSite(Agent):
    """Represents a bridge construction site that needs to be built."""

    def __init__(self, location: Location):
        """
        Initialize a bridge construction site.

        Args:
            location (Location): The location of the construction site.
        """
        super().__init__(location)
        self.__construction_progress = 0
        self.__max_construction = Config.bridge_construction_time
        self.__is_completed = False

    def get_construction_progress(self) -> int:
        """Get the current construction progress."""
        return self.__construction_progress

    def get_max_construction(self) -> int:
        """Get the maximum construction required."""
        return self.__max_construction

    def get_construction_percentage(self) -> float:
        """Get construction progress as a percentage."""
        return (self.__construction_progress / self.__max_construction) * 100

    def is_completed(self) -> bool:
        """Check if the construction is completed."""
        return self.__is_completed

    def advance_construction(self, amount: int = 1) -> None:
        """
        Advance the construction progress.

        Args:
            amount (int): Amount of construction progress to add.
        """
        self.__construction_progress = min(self.__construction_progress + amount, self.__max_construction)
        
        if self.__construction_progress >= self.__max_construction:
            self.__is_completed = True

    def act(self, environment: Environment) -> None:
        """
        Perform the construction site's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        # Construction sites don't act autonomously
        pass

    def __str__(self) -> str:
        """Return string representation of the construction site."""
        return f"BridgeConstructionSite at {self.get_location()} - {self.get_construction_percentage():.1f}% complete"
