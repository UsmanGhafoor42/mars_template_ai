#!/usr/bin/env python3
"""
Minimal GUI that definitely works - shows a simple grid with agents.
"""

import sys
import os
import random
import tkinter as tk
from tkinter import messagebox

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from controller.config import Config
from model.earth import Earth
from model.hero import ReedRichards, SueStorm, JohnnyStorm, BenGrimm
from model.bridge import BridgeConstructionSite, TeleportationBridge
from model.silver_surfer import SilverSurfer
from model.galactus import GalactusProjection, FranklinRichards
from model.future_foundation import FutureFoundationHQ
from model.location import Location


class MinimalGUI:
    """Minimal GUI that definitely works."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Earth Defense: Fantastic Four vs Galactus")
        self.root.geometry("800x600")
        
        # Create main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status frame
        status_frame = tk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.turn_label = tk.Label(status_frame, text="Turn: 0", font=("Arial", 14, "bold"))
        self.turn_label.pack(side=tk.LEFT)
        
        self.mission_label = tk.Label(status_frame, text="Mission: Active", font=("Arial", 14, "bold"))
        self.mission_label.pack(side=tk.LEFT, padx=(20, 0))
        
        # Grid frame
        grid_frame = tk.Frame(main_frame, bg='lightgray', relief='sunken', bd=2)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a simple 25x25 grid using buttons (more reliable than Canvas)
        self.buttons = []
        for row in range(25):
            button_row = []
            for col in range(25):
                btn = tk.Button(grid_frame, width=2, height=1, 
                              bg='white', relief='raised', bd=1,
                              font=('Arial', 6))
                btn.grid(row=row, column=col, padx=1, pady=1)
                button_row.append(btn)
            self.buttons.append(button_row)
        
        # Legend frame
        legend_frame = tk.Frame(main_frame)
        legend_frame.pack(fill=tk.X, pady=(10, 0))
        
        legend_text = """Legend: R=Reed Richards (Blue) | S=Sue Storm (Purple) | J=Johnny Storm (Red) | B=Ben Grimm (Orange) | ★=Silver Surfer (Gray) | G=Galactus (Dark Red) | █=Bridge (Green) | H=HQ (Gold) | F=Franklin (Yellow)"""
        legend_label = tk.Label(legend_frame, text=legend_text, font=("Arial", 9), wraplength=750)
        legend_label.pack()
        
        # Initialize simulation
        self.simulation_step = 0
        self.earth = Earth()
        self.agents = []
        self.heroes = []
        self.bridges = []
        self.mission_status = "Active"
        self.galactus_spawned = False
        self.silver_surfer_spawned = False
        self.is_running = False
        
        # Color mapping for buttons
        self.colors = {
            'ReedRichards': 'blue',
            'SueStorm': 'purple',
            'JohnnyStorm': 'red',
            'BenGrimm': 'orange',
            'SilverSurfer': 'gray',
            'GalactusProjection': 'darkred',
            'TeleportationBridge': 'green',
            'BridgeConstructionSite': 'lightgreen',
            'FutureFoundationHQ': 'gold',
            'FranklinRichards': 'yellow',
            'Empty': 'white'
        }
        
        # Text mapping for buttons
        self.texts = {
            'ReedRichards': 'R',
            'SueStorm': 'S',
            'JohnnyStorm': 'J',
            'BenGrimm': 'B',
            'SilverSurfer': '★',
            'GalactusProjection': 'G',
            'TeleportationBridge': '█',
            'BridgeConstructionSite': '▢',
            'FutureFoundationHQ': 'H',
            'FranklinRichards': 'F',
            'Empty': '.'
        }
        
        self.generate_initial_population()
        self.update_display()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("Minimal GUI created successfully!")
        print("You should see a 25x25 grid with colored buttons.")

    def generate_initial_population(self):
        """Generate the initial population of agents."""
        centre_x = self.earth.get_width() // 2
        centre_y = self.earth.get_height() // 2
        hq_location = Location(centre_x, centre_y)

        # Create Future Foundation HQ
        hq = FutureFoundationHQ(hq_location)
        self.earth.set_agent(hq, hq_location)
        self.earth.set_future_foundation_hq(hq_location)
        self.agents.append(hq)

        # Create Franklin Richards at HQ
        franklin = FranklinRichards(hq_location)
        self.earth.set_agent(franklin, hq_location)
        self.agents.append(franklin)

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
            self.earth.set_agent(hero, location)
            self.agents.append(hero)
            self.heroes.append(hero)

        # Create bridge construction sites
        self.create_bridge_sites()
        
        print(f"Created {len(self.agents)} agents total")
        print(f"Created {len(self.heroes)} heroes")
        print(f"Created {len(self.bridges)} bridges")

    def create_bridge_sites(self):
        """Create bridge construction sites across the Earth."""
        bridge_positions = [
            (5, 5), (10, 5), (15, 5), (20, 5),
            (5, 10), (15, 10), (20, 10),
            (5, 15), (10, 15), (15, 15), (20, 15),
            (5, 20), (10, 20), (15, 20), (20, 20)
        ]

        selected_positions = random.sample(bridge_positions, Config.num_bridges_required)

        for x, y in selected_positions:
            location = Location(x, y)
            if self.earth.get_agent(location) is None:
                construction_site = BridgeConstructionSite(location)
                self.earth.set_agent(construction_site, location)
                self.earth.add_bridge_location(location)
                self.agents.append(construction_site)
                self.bridges.append(construction_site)

    def update_display(self):
        """Update the visual display."""
        try:
            for row in range(25):
                for col in range(25):
                    location = Location(col, row)
                    agent = self.earth.get_agent(location)
                    
                    if agent:
                        agent_type = agent.__class__.__name__
                        color = self.colors.get(agent_type, 'white')
                        text = self.texts.get(agent_type, '.')
                    else:
                        color = 'white'
                        text = '.'
                    
                    # Update button
                    btn = self.buttons[row][col]
                    btn.config(bg=color, text=text)
            
            # Update status
            self.turn_label.config(text=f"Turn: {self.simulation_step}")
            self.mission_label.config(text=f"Mission: {self.mission_status}")
            
            # Force update
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"Display update error: {e}")

    def spawn_silver_surfer(self):
        """Spawn the Silver Surfer."""
        if self.silver_surfer_spawned:
            return

        edge_locations = []
        for x in range(self.earth.get_width()):
            edge_locations.append(Location(x, 0))
            edge_locations.append(Location(x, self.earth.get_height() - 1))
        for y in range(self.earth.get_height()):
            edge_locations.append(Location(0, y))
            edge_locations.append(Location(self.earth.get_width() - 1, y))

        for location in edge_locations:
            if self.earth.get_agent(location) is None:
                silver_surfer = SilverSurfer(location)
                self.earth.set_agent(silver_surfer, location)
                self.agents.append(silver_surfer)
                self.silver_surfer_spawned = True
                break

    def spawn_galactus(self):
        """Spawn Galactus projection."""
        if self.galactus_spawned:
            return

        edge_locations = []
        for x in range(self.earth.get_width()):
            edge_locations.append(Location(x, 0))
            edge_locations.append(Location(x, self.earth.get_height() - 1))
        for y in range(self.earth.get_height()):
            edge_locations.append(Location(0, y))
            edge_locations.append(Location(self.earth.get_width() - 1, y))

        for location in edge_locations:
            if self.earth.get_agent(location) is None:
                galactus = GalactusProjection(location)
                self.earth.set_agent(galactus, location)
                self.agents.append(galactus)
                self.galactus_spawned = True
                break

    def update_bridge_status(self):
        """Update bridge construction status."""
        for bridge in self.bridges:
            if isinstance(bridge, BridgeConstructionSite):
                if bridge.is_completed():
                    location = bridge.get_location()
                    self.earth.set_agent(None, location)
                    self.agents.remove(bridge)
                    self.bridges.remove(bridge)

                    operational_bridge = TeleportationBridge(location)
                    self.earth.set_agent(operational_bridge, location)
                    self.agents.append(operational_bridge)
                    self.bridges.append(operational_bridge)

    def check_mission_status(self):
        """Check if the mission has succeeded or failed."""
        franklin_location = self.earth.get_future_foundation_hq()
        if franklin_location:
            franklin_agent = self.earth.get_agent(franklin_location)
            if franklin_agent and hasattr(franklin_agent, 'is_captured') and franklin_agent.is_captured():
                self.mission_status = "Failed - Franklin Captured"
                return

        operational_bridges = 0
        for bridge in self.bridges:
            if isinstance(bridge, TeleportationBridge) and bridge.is_operational():
                operational_bridges += 1

        if operational_bridges >= Config.mission_success_threshold:
            self.mission_status = "Success - Earth Saved!"
        elif operational_bridges == 0:
            self.mission_status = "Failed - All Bridges Destroyed"
        else:
            self.mission_status = f"Active - {operational_bridges}/{len(self.bridges)} Bridges Operational"

    def update_simulation(self):
        """Update the simulation state."""
        if not self.is_running:
            return
            
        self.simulation_step += 1

        # Spawn threats at appropriate times
        if self.simulation_step == 5 and not self.silver_surfer_spawned:
            self.spawn_silver_surfer()
            print("Silver Surfer has arrived!")

        if self.simulation_step == Config.galactus_spawn_delay and not self.galactus_spawned:
            self.spawn_galactus()
            print("Galactus projection has appeared!")

        # Update all agents
        for hero in self.heroes:
            if hero.can_act():
                hero.act(self.earth)
            else:
                hero.update_recharge()

        for agent in self.agents:
            if agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection', 'FutureFoundationHQ']:
                agent.act(self.earth)

        # Update bridge status
        self.update_bridge_status()

        # Check mission status
        self.check_mission_status()

        # Update display
        self.update_display()

        # Schedule next update
        if self.is_running:
            self.root.after(1000, self.update_simulation)

    def start_simulation(self):
        """Start the simulation."""
        self.is_running = True
        print("Earth Defense Simulation Started!")
        print("Mission: Protect Franklin Richards and complete all teleportation bridges!")
        print("Threats: Silver Surfer will appear soon, followed by Galactus!")
        self.update_simulation()

    def on_closing(self):
        """Handle closing of the GUI window."""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.is_running = False
            self.root.destroy()

    def run(self):
        """Run the GUI."""
        self.start_simulation()
        self.root.mainloop()


if __name__ == "__main__":
    """Entry point for minimal GUI simulation."""
    try:
        app = MinimalGUI()
        app.run()
    except Exception as e:
        print(f"GUI Error: {e}")
        import traceback
        traceback.print_exc()
