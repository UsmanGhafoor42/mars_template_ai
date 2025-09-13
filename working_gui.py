#!/usr/bin/env python3
"""
Working GUI version of Earth Defense simulation.
This version is simplified to ensure the grid displays properly.
"""

import sys
import os
import time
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


class WorkingEarthDefenseGUI:
    """Working GUI for Earth Defense simulation."""

    def __init__(self):
        """Initialize the working GUI."""
        self.root = tk.Tk()
        self.root.title("Earth Defense: Fantastic Four vs Galactus")
        self.root.geometry("900x700")
        
        # Create main frame
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create status frame
        self.status_frame = tk.Frame(self.main_frame)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Status labels
        self.turn_label = tk.Label(self.status_frame, text="Turn: 0", font=("Arial", 12, "bold"))
        self.turn_label.pack(side=tk.LEFT)
        
        self.mission_label = tk.Label(self.status_frame, text="Mission: Active", font=("Arial", 12, "bold"))
        self.mission_label.pack(side=tk.LEFT, padx=20)
        
        # Create grid frame with scrollbar
        canvas_frame = tk.Frame(self.main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Create canvas for scrolling
        self.canvas = tk.Canvas(canvas_frame, bg='white')
        self.scrollbar_v = tk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollbar_h = tk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.scrollbar_v.set, xscrollcommand=self.scrollbar_h.set)
        
        self.scrollbar_v.pack(side="right", fill="y")
        self.scrollbar_h.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        # Create grid frame inside canvas
        self.grid_frame = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        
        # Create legend frame
        self.legend_frame = tk.Frame(self.main_frame)
        self.legend_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Legend
        legend_text = """
Legend: R=Reed Richards (Blue) | S=Sue Storm (Purple) | J=Johnny Storm (Red) | B=Ben Grimm (Orange)
        ★=Silver Surfer (Gray) | G=Galactus (Dark Red) | █=Operational Bridge (Green) | ▢=Construction Site (Light Green)
        H=Future Foundation HQ (Gold) | F=Franklin Richards (Yellow) | .=Empty (White)
        """
        self.legend_label = tk.Label(self.legend_frame, text=legend_text, font=("Arial", 8), justify=tk.LEFT)
        self.legend_label.pack()
        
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
        
        # Color mapping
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
        
        self.generate_initial_population()
        self.setup_grid()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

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

    def setup_grid(self):
        """Setup the visual grid."""
        # Clear existing grid
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        
        # Create grid cells
        self.grid_cells = []
        for row in range(self.earth.get_height()):
            row_cells = []
            for col in range(self.earth.get_width()):
                cell = tk.Canvas(self.grid_frame, width=20, height=20, 
                               bg='white', borderwidth=1, relief='solid')
                cell.grid(row=row, column=col, padx=1, pady=1)
                row_cells.append(cell)
            self.grid_cells.append(row_cells)
        
        # Update canvas scroll region
        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Initial grid update
        self.update_grid()

    def update_grid(self):
        """Update the visual grid."""
        try:
            for row in range(self.earth.get_height()):
                for col in range(self.earth.get_width()):
                    location = Location(col, row)
                    agent = self.earth.get_agent(location)
                    
                    if agent:
                        agent_type = agent.__class__.__name__
                        color = self.colors.get(agent_type, 'white')
                    else:
                        color = 'white'
                    
                    self.grid_cells[row][col].configure(bg=color)
            
            # Force update
            self.root.update_idletasks()
        except Exception as e:
            print(f"Grid update error: {e}")

    def update_status(self):
        """Update status labels."""
        try:
            self.turn_label.config(text=f"Turn: {self.simulation_step}")
            self.mission_label.config(text=f"Mission: {self.mission_status}")
        except Exception as e:
            print(f"Status update error: {e}")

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

        # Update GUI
        self.update_grid()
        self.update_status()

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
    """Entry point for working GUI simulation."""
    try:
        app = WorkingEarthDefenseGUI()
        app.run()
    except Exception as e:
        print(f"GUI Error: {e}")
        print("Please try running the console version instead:")
        print("python3 console_simulation.py")
