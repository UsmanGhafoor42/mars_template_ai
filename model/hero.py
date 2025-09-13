from __future__ import annotations

import random
from abc import ABC, abstractmethod
from typing import List, Optional, TYPE_CHECKING

from controller.config import Config
from model.agent import Agent
from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class Hero(Agent, ABC):
    """Abstract base class for Fantastic Four heroes."""

    def __init__(self, location: Location, name: str):
        """
        Initialize a hero with location and name.

        Args:
            location (Location): The hero's starting location.
            name (str): The hero's name.
        """
        super().__init__(location)
        self.__name = name
        self.__energy = Config.hero_initial_energy
        self.__max_energy = Config.hero_initial_energy
        self.__is_recharging = False
        self.__recharge_turns = 0

    def get_name(self) -> str:
        """Get the hero's name."""
        return self.__name

    def get_energy(self) -> int:
        """Get the hero's current energy."""
        return self.__energy

    def get_max_energy(self) -> int:
        """Get the hero's maximum energy."""
        return self.__max_energy

    def get_energy_percentage(self) -> float:
        """Get the hero's energy as a percentage."""
        return (self.__energy / self.__max_energy) * 100

    def drain_energy(self, amount: int) -> bool:
        """
        Drain energy from the hero.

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
        Restore energy to the hero.

        Args:
            amount (int): Amount of energy to restore.
        """
        self.__energy = min(self.__energy + amount, self.__max_energy)

    def is_recharging(self) -> bool:
        """Check if the hero is currently recharging."""
        return self.__is_recharging

    def start_recharging(self) -> None:
        """Start the recharging process."""
        self.__is_recharging = True
        self.__recharge_turns = 0

    def update_recharge(self) -> None:
        """Update the recharging process."""
        if self.__is_recharging:
            self.__recharge_turns += 1
            self.restore_energy(Config.hero_energy_recharge_rate)
            
            if self.__energy >= self.__max_energy:
                self.__is_recharging = False
                self.__recharge_turns = 0

    def can_act(self) -> bool:
        """Check if the hero can perform actions."""
        return not self.__is_recharging and self.__energy > 0

    def move_to(self, environment: Environment, target_location: Location) -> bool:
        """
        Move the hero to a target location.

        Args:
            environment (Environment): The environment to move in.
            target_location (Location): The target location.

        Returns:
            bool: True if movement was successful, False otherwise.
        """
        if not self.can_act():
            return False

        if not self.drain_energy(Config.hero_energy_drain_movement):
            return False

        # Clear current location
        environment.set_agent(None, self.get_location())
        
        # Set new location
        self.set_location(target_location)
        environment.set_agent(self, target_location)
        
        return True

    def find_nearest_bridge(self, environment: Environment) -> Optional[Location]:
        """
        Find the nearest bridge location.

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

    def find_nearest_threat(self, environment: Environment) -> Optional[Location]:
        """
        Find the nearest threat (Silver Surfer or Galactus).

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: The nearest threat location, or None if no threats exist.
        """
        threats = []
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                if agent:
                    agent_type = agent.__class__.__name__
                    if agent_type in ['SilverSurfer', 'GalactusProjection']:
                        threats.append(location)

        if not threats:
            return None

        nearest_threat = None
        min_distance = float('inf')

        for threat_location in threats:
            distance = environment.get_distance(self.get_location(), threat_location)
            if distance < min_distance:
                min_distance = distance
                nearest_threat = threat_location

        return nearest_threat

    @abstractmethod
    def use_special_ability(self, environment: Environment) -> bool:
        """
        Use the hero's special ability.

        Args:
            environment (Environment): The environment to use the ability in.

        Returns:
            bool: True if the ability was used successfully, False otherwise.
        """
        pass

    def act(self, environment: Environment) -> None:
        """
        Perform the hero's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        if self.__is_recharging:
            self.update_recharge()
            return

        if self.__energy <= 0:
            self.start_recharging()
            return

        # Hero-specific action logic
        self.perform_action(environment)

    @abstractmethod
    def perform_action(self, environment: Environment) -> None:
        """
        Perform the hero's specific action logic.

        Args:
            environment (Environment): The environment to act in.
        """
        pass


class ReedRichards(Hero):
    """Reed Richards - Strategic planner with threat prediction abilities."""

    def __init__(self, location: Location):
        super().__init__(location, "Reed Richards")
        self.__prediction_range = 3

    def use_special_ability(self, environment: Environment) -> bool:
        """Use strategic planning to predict threat movements."""
        if not self.drain_energy(Config.hero_energy_drain_ability):
            return False

        # Predict where threats will move next
        threats = []
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                if agent and agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection']:
                    threats.append((location, agent))

        # Strategic planning: prioritize protecting bridges
        nearest_bridge = self.find_nearest_bridge(environment)
        if nearest_bridge:
            # Move towards the bridge to protect it
            adjacent_locations = environment.get_free_adjacent_locations(nearest_bridge)
            if adjacent_locations:
                target_location = random.choice(adjacent_locations)
                return self.move_to(environment, target_location)

        return True

    def perform_action(self, environment: Environment) -> None:
        """Perform Reed's strategic action."""
        # Prioritize bridge construction and protection
        nearest_bridge = self.find_nearest_bridge(environment)
        if nearest_bridge:
            distance = environment.get_distance(self.get_location(), nearest_bridge)
            if distance > 1:
                # Move towards the bridge
                self.move_towards_target(environment, nearest_bridge)
            else:
                # Work on bridge construction when adjacent
                bridge_agent = environment.get_agent(nearest_bridge)
                if bridge_agent and hasattr(bridge_agent, 'advance_construction'):
                    if self.drain_energy(Config.hero_energy_drain_repair):
                        bridge_agent.advance_construction(2)  # Reed is efficient
        else:
            # Patrol for threats
            nearest_threat = self.find_nearest_threat(environment)
            if nearest_threat:
                self.move_towards_target(environment, nearest_threat)

    def move_towards_target(self, environment: Environment, target: Location) -> None:
        """Move towards a target location."""
        current_location = self.get_location()
        if environment.get_distance(current_location, target) <= 1:
            return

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
            self.move_to(environment, new_location)


class SueStorm(Hero):
    """Sue Storm - Shield generator with stealth abilities."""

    def __init__(self, location: Location):
        super().__init__(location, "Sue Storm")
        self.__shield_range = 2

    def use_special_ability(self, environment: Environment) -> bool:
        """Generate protective shields around allies."""
        if not self.drain_energy(Config.hero_energy_drain_ability):
            return False

        # Create shields around nearby allies
        nearby_locations = environment.get_locations_in_radius(self.get_location(), self.__shield_range)
        for location in nearby_locations:
            agent = environment.get_agent(location)
            if agent and isinstance(agent, Hero):
                # Boost ally's energy (representing shield protection)
                agent.restore_energy(10)

        return True

    def perform_action(self, environment: Environment) -> None:
        """Perform Sue's protective action."""
        # Look for allies to protect
        nearby_locations = environment.get_locations_in_radius(self.get_location(), self.__shield_range)
        allies_nearby = False
        
        for location in nearby_locations:
            agent = environment.get_agent(location)
            if agent and isinstance(agent, Hero) and agent != self:
                allies_nearby = True
                break

        if allies_nearby:
            # Use shield ability
            self.use_special_ability(environment)
        else:
            # Work on bridges when no allies to protect
            nearest_bridge = self.find_nearest_bridge(environment)
            if nearest_bridge:
                distance = environment.get_distance(self.get_location(), nearest_bridge)
                if distance > 1:
                    self.move_towards_target(environment, nearest_bridge)
                else:
                    # Work on bridge construction when adjacent
                    bridge_agent = environment.get_agent(nearest_bridge)
                    if bridge_agent and hasattr(bridge_agent, 'advance_construction'):
                        if self.drain_energy(Config.hero_energy_drain_repair):
                            bridge_agent.advance_construction(2)  # Sue is good at construction

    def move_towards_target(self, environment: Environment, target: Location) -> None:
        """Move towards a target location."""
        current_location = self.get_location()
        if environment.get_distance(current_location, target) <= 1:
            return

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
            self.move_to(environment, new_location)


class JohnnyStorm(Hero):
    """Johnny Storm - Ranged attacker with fire abilities."""

    def __init__(self, location: Location):
        super().__init__(location, "Johnny Storm")
        self.__attack_range = 3

    def use_special_ability(self, environment: Environment) -> bool:
        """Attack threats at range."""
        if not self.drain_energy(Config.hero_energy_drain_ability):
            return False

        # Find threats in range
        nearby_locations = environment.get_locations_in_radius(self.get_location(), self.__attack_range)
        for location in nearby_locations:
            agent = environment.get_agent(location)
            if agent and agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection']:
                # Damage the threat
                if hasattr(agent, 'take_damage'):
                    agent.take_damage(15)
                return True

        return False

    def perform_action(self, environment: Environment) -> None:
        """Perform Johnny's attack action."""
        # Look for threats to attack
        nearest_threat = self.find_nearest_threat(environment)
        if nearest_threat:
            distance = environment.get_distance(self.get_location(), nearest_threat)
            if distance <= self.__attack_range:
                # Attack the threat
                self.use_special_ability(environment)
            else:
                # Move towards the threat
                self.move_towards_target(environment, nearest_threat)
        else:
            # Work on bridges when no threats
            nearest_bridge = self.find_nearest_bridge(environment)
            if nearest_bridge:
                distance = environment.get_distance(self.get_location(), nearest_bridge)
                if distance > 1:
                    self.move_towards_target(environment, nearest_bridge)
                else:
                    # Work on bridge construction when adjacent
                    bridge_agent = environment.get_agent(nearest_bridge)
                    if bridge_agent and hasattr(bridge_agent, 'advance_construction'):
                        if self.drain_energy(Config.hero_energy_drain_repair):
                            bridge_agent.advance_construction(1)  # Johnny is average at construction

    def move_towards_target(self, environment: Environment, target: Location) -> None:
        """Move towards a target location."""
        current_location = self.get_location()
        if environment.get_distance(current_location, target) <= 1:
            return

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
            self.move_to(environment, new_location)


class BenGrimm(Hero):
    """Ben Grimm - Physical repair specialist and close combat expert."""

    def __init__(self, location: Location):
        super().__init__(location, "Ben Grimm")
        self.__repair_strength = 20

    def use_special_ability(self, environment: Environment) -> bool:
        """Repair damaged bridges."""
        if not self.drain_energy(Config.hero_energy_drain_ability):
            return False

        # Find damaged bridges nearby
        nearby_locations = environment.get_locations_in_radius(self.get_location(), 1)
        for location in nearby_locations:
            agent = environment.get_agent(location)
            if agent and agent.__class__.__name__ == 'TeleportationBridge':
                if hasattr(agent, 'repair'):
                    agent.repair(self.__repair_strength)
                    return True

        return False

    def perform_action(self, environment: Environment) -> None:
        """Perform Ben's repair and construction action."""
        # Look for bridges to work on
        nearest_bridge = self.find_nearest_bridge(environment)
        if nearest_bridge:
            distance = environment.get_distance(self.get_location(), nearest_bridge)
            if distance <= 1:
                # Work on the bridge (construction or repair)
                bridge_agent = environment.get_agent(nearest_bridge)
                if bridge_agent:
                    if hasattr(bridge_agent, 'advance_construction'):
                        # Construction site - build it
                        if self.drain_energy(Config.hero_energy_drain_repair):
                            bridge_agent.advance_construction(3)  # Ben is excellent at construction
                    elif hasattr(bridge_agent, 'repair'):
                        # Damaged bridge - repair it
                        self.use_special_ability(environment)
            else:
                # Move towards the bridge
                self.move_towards_target(environment, nearest_bridge)
        else:
            # Patrol for threats
            nearest_threat = self.find_nearest_threat(environment)
            if nearest_threat:
                self.move_towards_target(environment, nearest_threat)

    def move_towards_target(self, environment: Environment, target: Location) -> None:
        """Move towards a target location."""
        current_location = self.get_location()
        if environment.get_distance(current_location, target) <= 1:
            return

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
            self.move_to(environment, new_location)
