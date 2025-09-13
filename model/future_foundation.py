from __future__ import annotations

from typing import List, Optional, TYPE_CHECKING

from controller.config import Config
from model.agent import Agent
from model.location import Location

if TYPE_CHECKING:
    from model.environment import Environment


class FutureFoundationHQ(Agent):
    """Future Foundation Headquarters - Central coordination hub for the defense operation."""

    def __init__(self, location: Location):
        """
        Initialize the Future Foundation Headquarters.

        Args:
            location (Location): The HQ's location.
        """
        super().__init__(location)
        self.__intelligence_data = {}
        self.__threat_patterns = {}
        self.__resource_allocation = {}
        self.__mission_status = "Active"
        self.__coordination_level = 100

    def get_intelligence_data(self) -> dict:
        """Get current intelligence data."""
        return self.__intelligence_data.copy()

    def get_threat_patterns(self) -> dict:
        """Get current threat patterns."""
        return self.__threat_patterns.copy()

    def get_resource_allocation(self) -> dict:
        """Get current resource allocation."""
        return self.__resource_allocation.copy()

    def get_mission_status(self) -> str:
        """Get current mission status."""
        return self.__mission_status

    def get_coordination_level(self) -> int:
        """Get current coordination level."""
        return self.__coordination_level

    def update_intelligence(self, agent_type: str, location: Location, threat_level: int) -> None:
        """
        Update intelligence data about threats.

        Args:
            agent_type (str): Type of agent (SilverSurfer, GalactusProjection, etc.).
            location (Location): Location of the threat.
            threat_level (int): Level of threat (1-10).
        """
        if agent_type not in self.__intelligence_data:
            self.__intelligence_data[agent_type] = []
        
        self.__intelligence_data[agent_type].append({
            'location': location,
            'threat_level': threat_level,
            'timestamp': len(self.__intelligence_data[agent_type])
        })

    def analyze_threat_patterns(self, environment: Environment) -> None:
        """
        Analyze threat patterns to predict future movements.

        Args:
            environment (Environment): The environment to analyze.
        """
        # Analyze Silver Surfer movement patterns
        if 'SilverSurfer' in self.__intelligence_data:
            surfer_data = self.__intelligence_data['SilverSurfer']
            if len(surfer_data) >= 3:
                # Look for patterns in movement
                recent_locations = [data['location'] for data in surfer_data[-3:]]
                self.__threat_patterns['SilverSurfer'] = {
                    'pattern': 'predictable',
                    'likely_next_targets': self._predict_surfer_targets(environment, recent_locations)
                }

        # Analyze Galactus movement patterns
        if 'GalactusProjection' in self.__intelligence_data:
            galactus_data = self.__intelligence_data['GalactusProjection']
            if len(galactus_data) >= 2:
                recent_locations = [data['location'] for data in galactus_data[-2:]]
                self.__threat_patterns['GalactusProjection'] = {
                    'pattern': 'slow_advance',
                    'likely_next_targets': self._predict_galactus_targets(environment, recent_locations)
                }

    def _predict_surfer_targets(self, environment: Environment, recent_locations: List[Location]) -> List[Location]:
        """
        Predict likely targets for the Silver Surfer.

        Args:
            environment (Environment): The environment to analyze.
            recent_locations (List[Location]): Recent Silver Surfer locations.

        Returns:
            List[Location]: Predicted target locations.
        """
        # Find bridges that are not well protected
        bridge_locations = environment.get_bridge_locations()
        unprotected_bridges = []
        
        for bridge_location in bridge_locations:
            # Check if there are heroes nearby
            nearby_heroes = 0
            for y in range(environment.get_height()):
                for x in range(environment.get_width()):
                    location = Location(x, y)
                    agent = environment.get_agent(location)
                    if agent and agent.__class__.__name__ in ['ReedRichards', 'SueStorm', 'JohnnyStorm', 'BenGrimm']:
                        if environment.get_distance(location, bridge_location) <= 2:
                            nearby_heroes += 1
            
            if nearby_heroes == 0:
                unprotected_bridges.append(bridge_location)
        
        return unprotected_bridges

    def _predict_galactus_targets(self, environment: Environment, recent_locations: List[Location]) -> List[Location]:
        """
        Predict likely targets for Galactus.

        Args:
            environment (Environment): The environment to analyze.
            recent_locations (List[Location]): Recent Galactus locations.

        Returns:
            List[Location]: Predicted target locations.
        """
        targets = []
        
        # Franklin's location is always a priority target
        franklin_location = environment.get_future_foundation_hq()
        if franklin_location:
            targets.append(franklin_location)
        
        # Find largest bridge clusters
        bridge_cluster = self._find_largest_bridge_cluster(environment)
        if bridge_cluster:
            targets.append(bridge_cluster)
        
        return targets

    def _find_largest_bridge_cluster(self, environment: Environment) -> Optional[Location]:
        """
        Find the largest cluster of bridges.

        Args:
            environment (Environment): The environment to search in.

        Returns:
            Optional[Location]: Location with the largest bridge cluster.
        """
        bridge_locations = environment.get_bridge_locations()
        if not bridge_locations:
            return None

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

    def allocate_resources(self, environment: Environment) -> None:
        """
        Allocate resources based on current threat assessment.

        Args:
            environment (Environment): The environment to allocate resources in.
        """
        # Count active heroes
        active_heroes = 0
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                if agent and agent.__class__.__name__ in ['ReedRichards', 'SueStorm', 'JohnnyStorm', 'BenGrimm']:
                    if hasattr(agent, 'can_act') and agent.can_act():
                        active_heroes += 1

        # Count operational bridges
        operational_bridges = 0
        bridge_locations = environment.get_bridge_locations()
        for bridge_location in bridge_locations:
            agent = environment.get_agent(bridge_location)
            if agent and hasattr(agent, 'is_operational') and agent.is_operational():
                operational_bridges += 1

        # Update resource allocation
        self.__resource_allocation = {
            'active_heroes': active_heroes,
            'operational_bridges': operational_bridges,
            'total_bridges': len(bridge_locations),
            'coordination_level': self.__coordination_level
        }

    def update_mission_status(self, environment: Environment) -> None:
        """
        Update the overall mission status.

        Args:
            environment (Environment): The environment to check.
        """
        # Check if Franklin is captured
        franklin_location = environment.get_future_foundation_hq()
        if franklin_location:
            franklin_agent = environment.get_agent(franklin_location)
            if franklin_agent and hasattr(franklin_agent, 'is_captured') and franklin_agent.is_captured():
                self.__mission_status = "Failed - Franklin Captured"
                return

        # Check if all bridges are operational
        operational_bridges = 0
        bridge_locations = environment.get_bridge_locations()
        for bridge_location in bridge_locations:
            agent = environment.get_agent(bridge_location)
            if agent and hasattr(agent, 'is_operational') and agent.is_operational():
                operational_bridges += 1

        if operational_bridges >= Config.mission_success_threshold:
            self.__mission_status = "Success - Earth Saved"
        elif operational_bridges == 0:
            self.__mission_status = "Failed - All Bridges Destroyed"
        else:
            self.__mission_status = f"Active - {operational_bridges}/{len(bridge_locations)} Bridges Operational"

    def coordinate_heroes(self, environment: Environment) -> None:
        """
        Coordinate hero actions based on intelligence.

        Args:
            environment (Environment): The environment to coordinate in.
        """
        # This would involve sending strategic information to heroes
        # For now, we'll just update coordination level based on threat analysis
        threat_level = 0
        
        if 'SilverSurfer' in self.__threat_patterns:
            threat_level += 3
        if 'GalactusProjection' in self.__threat_patterns:
            threat_level += 5
        
        # Adjust coordination level based on threats
        if threat_level > 5:
            self.__coordination_level = max(50, self.__coordination_level - 5)
        else:
            self.__coordination_level = min(100, self.__coordination_level + 2)

    def act(self, environment: Environment) -> None:
        """
        Perform the Future Foundation HQ's action for this turn.

        Args:
            environment (Environment): The environment to act in.
        """
        # Update intelligence data
        self._scan_for_threats(environment)
        
        # Analyze threat patterns
        self.analyze_threat_patterns(environment)
        
        # Allocate resources
        self.allocate_resources(environment)
        
        # Update mission status
        self.update_mission_status(environment)
        
        # Coordinate heroes
        self.coordinate_heroes(environment)

    def _scan_for_threats(self, environment: Environment) -> None:
        """
        Scan the environment for threats and update intelligence.

        Args:
            environment (Environment): The environment to scan.
        """
        for y in range(environment.get_height()):
            for x in range(environment.get_width()):
                location = Location(x, y)
                agent = environment.get_agent(location)
                
                if agent:
                    agent_type = agent.__class__.__name__
                    if agent_type in ['SilverSurfer', 'GalactusProjection']:
                        threat_level = 5 if agent_type == 'SilverSurfer' else 10
                        self.update_intelligence(agent_type, location, threat_level)

    def __str__(self) -> str:
        """Return string representation of the Future Foundation HQ."""
        return f"FutureFoundationHQ at {self.get_location()} - {self.__mission_status} (Coordination: {self.__coordination_level}%)"
