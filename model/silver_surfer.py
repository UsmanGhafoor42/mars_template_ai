from __future__ import annotations

import random
from typing import List, Optional, TYPE_CHECKING

from controller.config import Config
from model.agent import Agent
from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class SilverSurfer(Agent):
    """Silver Surfer - Galactus' herald who sabotages bridge construction."""

    def __init__(self, location: Location):
        """
        Initialize the Silver Surfer.

        Args:
            location (Location): The Silver Surfer's starting location.
        """
        super().__init__(location)
        self.__energy = Config.silver_surfer_initial_energy
        self.__max_energy = Config.silver_surfer_initial_energy
        self.__is_retreating = False
        self.__retreat_turns = 0
        self.__max_retreat_turns = 3
        self.__last_attack_location = None

    def get_energy(self) -> int:
        """Get the Silver Surfer's current energy."""
        return self.__energy

    def get_max_energy(self) -> int:
        """Get the Silver Surfer's maximum energy."""
        return self.__max_energy

    def get_energy_percentage(self) -> float:
        """Get energy as a percentage."""
        return (self.__energy / self.__max_energy) * 100

    def is_retreating(self) -> bool:
        """Check if the Silver Surfer is currently retreating."""
        return self.__is_retreating

    def drain_energy(self, amount: int) -> bool:
        """
        Drain energy from the Silver Surfer.

        Args:
            amount (int): Amount of energy to drain.

        Returns:
            bool: True if energy was successfully drained, False if insufficient energy.
        """
        if self.__energy >= amount:
            self.__energy -= amount
            return True
        return False

    def restore_energy(self, amount: int) -> None:
        """
        Restore energy to the Silver Surfer.

        Args:
            amount (int): Amount of energy to restore.
        """
        self.__energy = min(self.__energy + amount, self.__max_energy)

    def take_damage(self, amount: int) -> None:
        """
        Take damage from hero attacks.

        Args:
            amount (int): Amount of damage to take.
        """
        self.__energy = max(0, self.__energy - amount)
        
        if self.__energy <= Config.silver_surfer_retreat_threshold:
            self.__is_retreating = True
            self.__retreat_turns = 0

    def find_nearest_bridge(self, environment: Environment) -> Optional[Location]:
        """
        Find the nearest bridge to attack.

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: The nearest bridge location, or None if no bridges exist.
        """
        bridge_locations = environment.get_bridge_locations()
        if not bridge_locations:
            return None

        nearest_bridge = None
        min_distance = float('inf')

        for bridge_location in bridge_locations:
            distance = environment.get_distance(self.get_location(), bridge_location)
            if distance < min_distance:
                min_distance = distance
                nearest_bridge = bridge_location

        return nearest_bridge

    def find_nearest_hero(self, environment: Environment) -> Optional[Location]:
        """
        Find the nearest hero.

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: The nearest hero location, or None if no heroes exist.
        """
        heroes = []
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                if agent and agent.__class__.__name__ in ['ReedRichards', 'SueStorm', 'JohnnyStorm', 'BenGrimm']:
                    heroes.append(location)

        if not heroes:
            return None

        nearest_hero = None
        min_distance = float('inf')

        for hero_location in heroes:
            distance = environment.get_distance(self.get_location(), hero_location)
            if distance < min_distance:
                min_distance = distance
                nearest_hero = hero_location

        return nearest_hero

    def can_attack_bridge(self, environment: Environment, bridge_location: Location) -> bool:
        """
        Check if the Silver Surfer can attack a bridge.

        Args:
            environment (Environment): The environment to check in.
            bridge_location (Location): The bridge location to check.

        Returns:
            bool: True if the bridge can be attacked, False otherwise.
        """
        # Check if there's a hero blocking the path
        heroes = []
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                if agent and agent.__class__.__name__ in ['ReedRichards', 'SueStorm', 'JohnnyStorm', 'BenGrimm']:
                    heroes.append(location)

        # If there's a hero adjacent to the bridge, can't attack
        bridge_adjacent = environment.get_adjacent_locations(bridge_location)
        for adjacent_location in bridge_adjacent:
            if adjacent_location in heroes:
                return False

        return True

    def attack_bridge(self, environment: Environment, bridge_location: Location) -> bool:
        """
        Attack a bridge to damage it.

        Args:
            environment (Environment): The environment to attack in.
            bridge_location (Location): The bridge location to attack.

        Returns:
            bool: True if the attack was successful, False otherwise.
        """
        if not self.drain_energy(Config.silver_surfer_energy_drain_attack):
            return False

        agent = environment.get_agent(bridge_location)
        if agent and agent.__class__.__name__ in ['TeleportationBridge', 'BridgeConstructionSite']:
            if hasattr(agent, 'take_damage'):
                agent.take_damage(10)
            elif hasattr(agent, 'advance_construction'):
                # For construction sites, reduce progress
                agent.advance_construction(-2)
            self.__last_attack_location = bridge_location
            return True

        return False

    def move_towards_target(self, environment: Environment, target: Location) -> bool:
        """
        Move towards a target location.

        Args:
            environment (Environment): The environment to move in.
            target (Location): The target location.

        Returns:
            bool: True if movement was successful, False otherwise.
        """
        if not self.drain_energy(Config.silver_surfer_energy_drain_movement):
            return False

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
        if environment.get_agent(new_location) is None:
            # Clear current location
            environment.set_agent(None, current_location)
            
            # Set new location
            self.set_location(new_location)
            environment.set_agent(self, new_location)
            return True

        return False

    def retreat(self, environment: Environment) -> bool:
        """
        Retreat from the current area to recover energy.

        Args:
            environment (Environment): The environment to retreat in.

        Returns:
            bool: True if retreat was successful, False otherwise.
        """
        if not self.__is_retreating:
            return False

        self.__retreat_turns += 1
        
        # Move away from the last attack location or heroes
        if self.__last_attack_location:
            # Move away from the last attack location
            current_location = self.get_location()
            dx = current_location.get_x() - self.__last_attack_location.get_x()
            dy = current_location.get_y() - self.__last_attack_location.get_y()

            # Handle wrapping
            if abs(dx) > environment.get_width() // 2:
                dx = dx - environment.get_width() if dx > 0 else dx + environment.get_width()
            if abs(dy) > environment.get_height() // 2:
                dy = dy - environment.get_height() if dy > 0 else dy + environment.get_height()

            # Move away from the attack location
            new_x = (current_location.get_x() + (1 if dx > 0 else -1 if dx < 0 else 0)) % environment.get_width()
            new_y = (current_location.get_y() + (1 if dy > 0 else -1 if dy < 0 else 0)) % environment.get_height()
            
            new_location = Location(new_x, new_y)
            if environment.get_agent(new_location) is None:
                # Clear current location
                environment.set_agent(None, current_location)
                
                # Set new location
                self.set_location(new_location)
                environment.set_agent(self, new_location)
        else:
            # Random retreat if no last attack location
            adjacent_locations = environment.get_free_adjacent_locations(self.get_location())
            if adjacent_locations:
                new_location = random.choice(adjacent_locations)
                current_location = self.get_location()
                
                # Clear current location
                environment.set_agent(None, current_location)
                
                # Set new location
                self.set_location(new_location)
                environment.set_agent(self, new_location)

        # Restore energy during retreat
        self.restore_energy(Config.silver_surfer_recovery_rate)

        # Check if retreat is complete
        if self.__retreat_turns >= self.__max_retreat_turns or self.__energy >= self.__max_energy * 0.8:
            self.__is_retreating = False
            self.__retreat_turns = 0

        return True

    def act(self, environment: Environment) -> None:
        """
        Perform the Silver Surfer's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        if self.__is_retreating:
            self.retreat(environment)
            return

        # Check if energy is too low
        if self.__energy <= Config.silver_surfer_retreat_threshold:
            self.__is_retreating = True
            self.__retreat_turns = 0
            return

        # Find the nearest bridge to attack
        nearest_bridge = self.find_nearest_bridge(environment)
        if nearest_bridge:
            distance = environment.get_distance(self.get_location(), nearest_bridge)
            
            if distance <= 1:
                # Attack the bridge if possible
                if self.can_attack_bridge(environment, nearest_bridge):
                    self.attack_bridge(environment, nearest_bridge)
                else:
                    # Hero is blocking, retreat
                    self.__is_retreating = True
                    self.__retreat_turns = 0
            else:
                # Move towards the bridge
                self.move_towards_target(environment, nearest_bridge)
        else:
            # No bridges to attack, patrol randomly
            adjacent_locations = environment.get_free_adjacent_locations(self.get_location())
            if adjacent_locations:
                new_location = random.choice(adjacent_locations)
                current_location = self.get_location()
                
                # Clear current location
                environment.set_agent(None, current_location)
                
                # Set new location
                self.set_location(new_location)
                environment.set_agent(self, new_location)

    def __str__(self) -> str:
        """Return string representation of the Silver Surfer."""
        status = "Retreating" if self.__is_retreating else "Active"
        return f"SilverSurfer at {self.get_location()} - {status} ({self.get_energy_percentage():.1f}% energy)"
