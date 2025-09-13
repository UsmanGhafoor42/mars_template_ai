import random
import time
from typing import List, Optional

from controller.config import Config
from model.bridge import BridgeConstructionSite, TeleportationBridge
from model.earth import Earth
from model.future_foundation import FutureFoundationHQ
from model.galactus import FranklinRichards, GalactusProjection
from model.hero import BenGrimm, JohnnyStorm, ReedRichards, SueStorm
from model.location import Location
from model.silver_surfer import SilverSurfer
from view.gui import Gui


class EarthDefenseSimulator:
    """Simulator for the Earth Defense scenario featuring Fantastic Four vs Galactus."""

    def __init__(self) -> None:
        """
        Initialize the Earth Defense Simulator.

        Initializes the simulation step, the Earth environment, and generates the initial population of agents.
        """
        self.__simulation_step = 0
        self.__earth = Earth()
        self.__agents = []
        self.__heroes = []
        self.__bridges = []
        self.__is_running = False
        self.__mission_status = "Active"
        self.__galactus_spawned = False
        self.__silver_surfer_spawned = False

        # Generate initial population
        self.__generate_initial_population()

        # Setup GUI
        agent_colours = {
            ReedRichards: "blue",
            SueStorm: "purple", 
            JohnnyStorm: "red",
            BenGrimm: "orange",
            SilverSurfer: "gray",
            GalactusProjection: "darkred",
            TeleportationBridge: "green",
            BridgeConstructionSite: "lightgreen",
            FutureFoundationHQ: "gold",
            FranklinRichards: "yellow",
            None: "white"
        }
        self.__gui = Gui(self.__earth, agent_colours)
        self.__gui.render()

    def __generate_initial_population(self) -> None:
        """Generate the initial population of agents on Earth."""
        centre_x = self.__earth.get_width() // 2
        centre_y = self.__earth.get_height() // 2
        hq_location = Location(centre_x, centre_y)

        # Create Future Foundation HQ
        hq = FutureFoundationHQ(hq_location)
        self.__earth.set_agent(hq, hq_location)
        self.__earth.set_future_foundation_hq(hq_location)
        self.__agents.append(hq)

        # Create Franklin Richards at HQ
        franklin = FranklinRichards(hq_location)
        self.__earth.set_agent(franklin, hq_location)
        self.__agents.append(franklin)

        # Create Fantastic Four heroes around HQ
        hero_locations = [
            Location(centre_x - 2, centre_y - 2),  # Reed Richards
            Location(centre_x + 2, centre_y - 2),  # Sue Storm
            Location(centre_x - 2, centre_y + 2),   # Johnny Storm
            Location(centre_x + 2, centre_y + 2)    # Ben Grimm
        ]

        heroes = [
            ReedRichards(hero_locations[0]),
            SueStorm(hero_locations[1]),
            JohnnyStorm(hero_locations[2]),
            BenGrimm(hero_locations[3])
        ]

        for i, hero in enumerate(heroes):
            location = hero_locations[i]
            self.__earth.set_agent(hero, location)
            self.__agents.append(hero)
            self.__heroes.append(hero)

        # Create bridge construction sites
        self.__create_bridge_sites()

    def __create_bridge_sites(self) -> None:
        """Create bridge construction sites across the Earth."""
        # Create bridges in strategic locations
        bridge_positions = [
            (5, 5), (10, 5), (15, 5), (20, 5),
            (5, 10), (15, 10), (20, 10),
            (5, 15), (10, 15), (15, 15), (20, 15),
            (5, 20), (10, 20), (15, 20), (20, 20)
        ]

        # Select random positions for bridges
        selected_positions = random.sample(bridge_positions, Config.num_bridges_required)

        for x, y in selected_positions:
            location = Location(x, y)
            if self.__earth.get_agent(location) is None:
                # Create construction site
                construction_site = BridgeConstructionSite(location)
                self.__earth.set_agent(construction_site, location)
                self.__earth.add_bridge_location(location)
                self.__agents.append(construction_site)
                self.__bridges.append(construction_site)

    def __spawn_silver_surfer(self) -> None:
        """Spawn the Silver Surfer after a delay."""
        if self.__silver_surfer_spawned:
            return

        # Spawn Silver Surfer at a random edge location
        edge_locations = []
        for x in range(self.__earth.get_width()):
            edge_locations.append(Location(x, 0))
            edge_locations.append(Location(x, self.__earth.get_height() - 1))
        for y in range(self.__earth.get_height()):
            edge_locations.append(Location(0, y))
            edge_locations.append(Location(self.__earth.get_width() - 1, y))

        # Find a free edge location
        for location in edge_locations:
            if self.__earth.get_agent(location) is None:
                silver_surfer = SilverSurfer(location)
                self.__earth.set_agent(silver_surfer, location)
                self.__agents.append(silver_surfer)
                self.__silver_surfer_spawned = True
                break

    def __spawn_galactus(self) -> None:
        """Spawn Galactus projection after a delay."""
        if self.__galactus_spawned:
            return

        # Spawn Galactus at a random edge location
        edge_locations = []
        for x in range(self.__earth.get_width()):
            edge_locations.append(Location(x, 0))
            edge_locations.append(Location(x, self.__earth.get_height() - 1))
        for y in range(self.__earth.get_height()):
            edge_locations.append(Location(0, y))
            edge_locations.append(Location(self.__earth.get_width() - 1, y))

        # Find a free edge location
        for location in edge_locations:
            if self.__earth.get_agent(location) is None:
                galactus = GalactusProjection(location)
                self.__earth.set_agent(galactus, location)
                self.__agents.append(galactus)
                self.__galactus_spawned = True
                break

    def __update_bridge_status(self) -> None:
        """Update bridge construction status."""
        for bridge in self.__bridges:
            if isinstance(bridge, BridgeConstructionSite):
                if bridge.is_completed():
                    # Convert construction site to operational bridge
                    location = bridge.get_location()
                    self.__earth.set_agent(None, location)
                    self.__agents.remove(bridge)
                    self.__bridges.remove(bridge)

                    # Create operational bridge
                    operational_bridge = TeleportationBridge(location)
                    self.__earth.set_agent(operational_bridge, location)
                    self.__agents.append(operational_bridge)
                    self.__bridges.append(operational_bridge)

    def __check_mission_status(self) -> None:
        """Check if the mission has succeeded or failed."""
        # Check if Franklin is captured
        franklin_location = self.__earth.get_future_foundation_hq()
        if franklin_location:
            franklin_agent = self.__earth.get_agent(franklin_location)
            if franklin_agent and hasattr(franklin_agent, 'is_captured') and franklin_agent.is_captured():
                self.__mission_status = "Failed - Franklin Captured"
                return

        # Check if all bridges are operational
        operational_bridges = 0
        for bridge in self.__bridges:
            if isinstance(bridge, TeleportationBridge) and bridge.is_operational():
                operational_bridges += 1

        if operational_bridges >= Config.mission_success_threshold:
            self.__mission_status = "Success - Earth Saved!"
        elif operational_bridges == 0:
            self.__mission_status = "Failed - All Bridges Destroyed"
        else:
            self.__mission_status = f"Active - {operational_bridges}/{len(self.__bridges)} Bridges Operational"

    def __update_heroes(self) -> None:
        """Update hero actions and energy."""
        for hero in self.__heroes:
            if hero.can_act():
                hero.act(self.__earth)
            else:
                # Hero is recharging
                hero.update_recharge()

    def __update_threats(self) -> None:
        """Update threat actions."""
        for agent in self.__agents:
            if agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection']:
                agent.act(self.__earth)

    def __update_hq(self) -> None:
        """Update Future Foundation HQ coordination."""
        for agent in self.__agents:
            if agent.__class__.__name__ == 'FutureFoundationHQ':
                agent.act(self.__earth)

    def run(self) -> None:
        """Run the simulation."""
        self.__is_running = True
        print("Earth Defense Simulation Started!")
        print("Mission: Protect Franklin Richards and complete all teleportation bridges!")
        print("Threats: Silver Surfer will appear soon, followed by Galactus!")
        print("Press Ctrl+C to stop the simulation.")

        try:
            while self.__is_running:
                self.__update()
                try:
                    self.__render()
                except Exception as e:
                    print(f"GUI rendering error: {e}")
                    print("Continuing simulation without GUI...")
                    self.__is_running = False
                    break
                
                time.sleep(1)
                
                if self.__gui.is_closed():
                    self.__is_running = False
                
                # Check for mission end conditions
                if self.__mission_status.startswith("Success") or self.__mission_status.startswith("Failed"):
                    print(f"\nMission Status: {self.__mission_status}")
                    print("Simulation ended.")
                    break

        except KeyboardInterrupt:
            print("\nSimulation stopped by user.")
            self.__is_running = False
        except Exception as e:
            print(f"Simulation error: {e}")
            self.__is_running = False

    def __render(self) -> None:
        """Render the current state of the simulation."""
        self.__gui.render()

    def __update(self) -> None:
        """Update the simulation state."""
        self.__simulation_step += 1

        # Spawn threats at appropriate times
        if self.__simulation_step == 5 and not self.__silver_surfer_spawned:
            self.__spawn_silver_surfer()
            print("Silver Surfer has arrived! She's targeting the bridges!")

        if self.__simulation_step == Config.galactus_spawn_delay and not self.__galactus_spawned:
            self.__spawn_galactus()
            print("Galactus projection has appeared! He's moving towards Franklin!")

        # Update all agents
        self.__update_heroes()
        self.__update_threats()
        self.__update_hq()

        # Update bridge status
        self.__update_bridge_status()

        # Check mission status
        self.__check_mission_status()

        # Print status every 10 turns
        if self.__simulation_step % 10 == 0:
            self.__print_status()

    def __print_status(self) -> None:
        """Print current simulation status."""
        print(f"\n--- Turn {self.__simulation_step} ---")
        print(f"Mission Status: {self.__mission_status}")
        
        # Count active heroes
        active_heroes = sum(1 for hero in self.__heroes if hero.can_act())
        print(f"Active Heroes: {active_heroes}/4")
        
        # Count operational bridges
        operational_bridges = sum(1 for bridge in self.__bridges 
                                if isinstance(bridge, TeleportationBridge) and bridge.is_operational())
        print(f"Operational Bridges: {operational_bridges}/{len(self.__bridges)}")
        
        # Check threats
        if self.__silver_surfer_spawned:
            print("Silver Surfer: Active")
        if self.__galactus_spawned:
            print("Galactus: Active")

    def get_mission_status(self) -> str:
        """Get the current mission status."""
        return self.__mission_status

    def get_simulation_step(self) -> int:
        """Get the current simulation step."""
        return self.__simulation_step


if __name__ == "__main__":
    """
    Entry point for running the Earth Defense simulation.
    """
    simulation = EarthDefenseSimulator()
    simulation.run()
