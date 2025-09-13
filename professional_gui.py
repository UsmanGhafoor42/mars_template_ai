#!/usr/bin/env python3
"""
Professional GUI for Earth Defense simulation.
Features: Action messages, better visuals, interactive elements, and game-like interface.
"""

import sys
import os
import random
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time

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


class ProfessionalEarthDefenseGUI:
    """Professional GUI with game-like interface and action messages."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Earth Defense: Fantastic Four vs Galactus")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1a1a1a')
        
        # Style configuration
        self.setup_styles()
        
        # Create main layout
        self.create_main_layout()
        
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
        self.action_messages = []
        
        # Color and text mapping
        self.setup_visual_mapping()
        
        # Generate initial population
        self.generate_initial_population()
        self.setup_grid()
        
        # Initialize display
        self.update_display()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("Professional GUI created successfully!")

    def setup_styles(self):
        """Setup custom styles for the GUI."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#ffffff', background='#1a1a1a')
        style.configure('Status.TLabel', font=('Arial', 12, 'bold'), foreground='#00ff00', background='#1a1a1a')
        style.configure('Mission.TLabel', font=('Arial', 10), foreground='#ffff00', background='#1a1a1a')
        style.configure('Action.TLabel', font=('Arial', 9), foreground='#ffffff', background='#2a2a2a')

    def create_main_layout(self):
        """Create the main layout with panels."""
        # Top panel - Title and status
        top_frame = tk.Frame(self.root, bg='#1a1a1a', height=100)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        top_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(top_frame, text="🛡️ EARTH DEFENSE: FANTASTIC FOUR vs GALACTUS 🚀", 
                              font=('Arial', 18, 'bold'), fg='#ffffff', bg='#1a1a1a')
        title_label.pack(pady=5)
        
        # Status frame
        status_frame = tk.Frame(top_frame, bg='#1a1a1a')
        status_frame.pack(fill=tk.X, pady=5)
        
        self.turn_label = tk.Label(status_frame, text="Turn: 0", 
                                  font=('Arial', 14, 'bold'), fg='#00ff00', bg='#1a1a1a')
        self.turn_label.pack(side=tk.LEFT)
        
        self.mission_label = tk.Label(status_frame, text="Mission: Active", 
                                     font=('Arial', 14, 'bold'), fg='#ffff00', bg='#1a1a1a')
        self.mission_label.pack(side=tk.LEFT, padx=20)
        
        # Mission progress
        self.progress_label = tk.Label(status_frame, text="Bridges: 0/8", 
                                      font=('Arial', 12), fg='#ffffff', bg='#1a1a1a')
        self.progress_label.pack(side=tk.LEFT, padx=20)
        
        # Main content area
        main_content = tk.Frame(self.root, bg='#1a1a1a')
        main_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Game grid
        left_panel = tk.Frame(main_content, bg='#2a2a2a', relief='raised', bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Grid title
        grid_title = tk.Label(left_panel, text="🌍 EARTH DEFENSE GRID", 
                             font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        grid_title.pack(pady=5)
        
        # Grid frame with scrollbars
        grid_container = tk.Frame(left_panel, bg='#2a2a2a')
        grid_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Create canvas for scrolling
        self.canvas = tk.Canvas(grid_container, bg='#333333', highlightthickness=0)
        self.scrollbar_v = tk.Scrollbar(grid_container, orient="vertical", command=self.canvas.yview)
        self.scrollbar_h = tk.Scrollbar(grid_container, orient="horizontal", command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=self.scrollbar_v.set, xscrollcommand=self.scrollbar_h.set)
        
        self.scrollbar_v.pack(side="right", fill="y")
        self.scrollbar_h.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        # Grid frame inside canvas
        self.grid_frame = tk.Frame(self.canvas, bg='#333333')
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        
        # Right panel - Information and controls
        right_panel = tk.Frame(main_content, bg='#2a2a2a', width=300, relief='raised', bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # Legend section
        legend_frame = tk.Frame(right_panel, bg='#2a2a2a')
        legend_frame.pack(fill=tk.X, padx=10, pady=10)
        
        legend_title = tk.Label(legend_frame, text="🎮 LEGEND", 
                               font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        legend_title.pack()
        
        # Legend items
        legend_items = [
            ("🔵 R", "Reed Richards (Strategic)"),
            ("🟣 S", "Sue Storm (Shields)"),
            ("🔴 J", "Johnny Storm (Fire)"),
            ("🟠 B", "Ben Grimm (Repair)"),
            ("⚫ ★", "Silver Surfer (Saboteur)"),
            ("🔴 G", "Galactus (Destroyer)"),
            ("🟢 █", "Operational Bridge"),
            ("🟢 ▢", "Construction Site"),
            ("🟡 H", "Future Foundation HQ"),
            ("🟡 F", "Franklin Richards")
        ]
        
        for symbol, description in legend_items:
            item_frame = tk.Frame(legend_frame, bg='#2a2a2a')
            item_frame.pack(fill=tk.X, pady=2)
            
            symbol_label = tk.Label(item_frame, text=symbol, font=('Arial', 10, 'bold'), 
                                   fg='#ffffff', bg='#2a2a2a')
            symbol_label.pack(side=tk.LEFT)
            
            desc_label = tk.Label(item_frame, text=description, font=('Arial', 9), 
                                 fg='#cccccc', bg='#2a2a2a')
            desc_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # Action log section
        action_frame = tk.Frame(right_panel, bg='#2a2a2a')
        action_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        action_title = tk.Label(action_frame, text="📋 ACTION LOG", 
                               font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        action_title.pack()
        
        # Action log with scrollbar
        action_log_frame = tk.Frame(action_frame, bg='#2a2a2a')
        action_log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.action_text = tk.Text(action_log_frame, height=15, width=35, 
                                  bg='#1a1a1a', fg='#00ff00', font=('Courier', 9),
                                  wrap=tk.WORD, state=tk.DISABLED)
        action_scrollbar = tk.Scrollbar(action_log_frame, orient="vertical", command=self.action_text.yview)
        self.action_text.configure(yscrollcommand=action_scrollbar.set)
        
        action_scrollbar.pack(side="right", fill="y")
        self.action_text.pack(side="left", fill="both", expand=True)
        
        # Control buttons
        control_frame = tk.Frame(right_panel, bg='#2a2a2a')
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.start_button = tk.Button(control_frame, text="🚀 START SIMULATION", 
                                     font=('Arial', 10, 'bold'), bg='#00aa00', fg='white',
                                     command=self.start_simulation, relief='raised', bd=2)
        self.start_button.pack(fill=tk.X, pady=2)
        
        self.pause_button = tk.Button(control_frame, text="⏸️ PAUSE", 
                                     font=('Arial', 10, 'bold'), bg='#ffaa00', fg='white',
                                     command=self.pause_simulation, relief='raised', bd=2)
        self.pause_button.pack(fill=tk.X, pady=2)
        
        self.reset_button = tk.Button(control_frame, text="🔄 RESET", 
                                     font=('Arial', 10, 'bold'), bg='#aa0000', fg='white',
                                     command=self.reset_simulation, relief='raised', bd=2)
        self.reset_button.pack(fill=tk.X, pady=2)

    def setup_visual_mapping(self):
        """Setup visual mapping for agents."""
        self.colors = {
            'ReedRichards': '#0066cc',
            'SueStorm': '#9966cc',
            'JohnnyStorm': '#cc3300',
            'BenGrimm': '#ff6600',
            'SilverSurfer': '#666666',
            'GalactusProjection': '#8B0000',
            'TeleportationBridge': '#00cc00',
            'BridgeConstructionSite': '#66ff66',
            'FutureFoundationHQ': '#ffcc00',
            'FranklinRichards': '#ffff00',
            'Empty': '#333333'
        }
        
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
        
        self.add_action_message("🛡️ Earth Defense simulation initialized!")
        self.add_action_message(f"Created {len(self.heroes)} Fantastic Four heroes")
        self.add_action_message(f"Created {len(self.bridges)} bridge construction sites")
        self.add_action_message("🎯 Mission: Protect Franklin and complete all bridges!")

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
        for row in range(25):
            row_cells = []
            for col in range(25):
                cell = tk.Button(self.grid_frame, width=2, height=1, 
                               bg='#333333', fg='white', relief='raised', bd=1,
                               font=('Arial', 8, 'bold'), state='disabled')
                cell.grid(row=row, column=col, padx=1, pady=1)
                row_cells.append(cell)
            self.grid_cells.append(row_cells)
        
        # Update canvas scroll region
        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def add_action_message(self, message):
        """Add a message to the action log."""
        timestamp = f"[Turn {self.simulation_step}]"
        full_message = f"{timestamp} {message}\n"
        
        self.action_text.config(state=tk.NORMAL)
        self.action_text.insert(tk.END, full_message)
        self.action_text.see(tk.END)
        self.action_text.config(state=tk.DISABLED)
        
        # Keep only last 100 messages
        lines = self.action_text.get("1.0", tk.END).split('\n')
        if len(lines) > 100:
            self.action_text.config(state=tk.NORMAL)
            self.action_text.delete("1.0", f"{len(lines)-100}.0")
            self.action_text.config(state=tk.DISABLED)

    def update_display(self):
        """Update the visual display."""
        try:
            for row in range(25):
                for col in range(25):
                    location = Location(col, row)
                    agent = self.earth.get_agent(location)
                    
                    if agent:
                        agent_type = agent.__class__.__name__
                        color = self.colors.get(agent_type, '#333333')
                        text = self.texts.get(agent_type, '.')
                    else:
                        color = '#333333'
                        text = '.'
                    
                    # Update button
                    btn = self.grid_cells[row][col]
                    btn.config(bg=color, text=text)
            
            # Update status
            self.turn_label.config(text=f"Turn: {self.simulation_step}")
            self.mission_label.config(text=f"Mission: {self.mission_status}")
            
            # Update progress
            operational_bridges = sum(1 for bridge in self.bridges 
                                    if isinstance(bridge, TeleportationBridge) and bridge.is_operational())
            self.progress_label.config(text=f"Bridges: {operational_bridges}/8")
            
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
                self.add_action_message("⚠️ Silver Surfer has arrived! She's targeting the bridges!")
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
                self.add_action_message("🔥 Galactus projection has appeared! He's moving towards Franklin!")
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
                    self.add_action_message("✅ Bridge completed and operational!")

    def check_mission_status(self):
        """Check if the mission has succeeded or failed."""
        franklin_location = self.earth.get_future_foundation_hq()
        if franklin_location:
            franklin_agent = self.earth.get_agent(franklin_location)
            if franklin_agent and hasattr(franklin_agent, 'is_captured') and franklin_agent.is_captured():
                self.mission_status = "Failed - Franklin Captured"
                self.add_action_message("💀 MISSION FAILED: Franklin Richards has been captured!")
                return

        operational_bridges = 0
        for bridge in self.bridges:
            if isinstance(bridge, TeleportationBridge) and bridge.is_operational():
                operational_bridges += 1

        if operational_bridges >= Config.mission_success_threshold:
            self.mission_status = "Success - Earth Saved!"
            self.add_action_message("🎉 MISSION SUCCESS: Earth has been saved! All bridges operational!")
        elif operational_bridges == 0:
            self.mission_status = "Failed - All Bridges Destroyed"
            self.add_action_message("💥 MISSION FAILED: All bridges have been destroyed!")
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

        if self.simulation_step == Config.galactus_spawn_delay and not self.galactus_spawned:
            self.spawn_galactus()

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
        if not self.is_running:
            self.is_running = True
            self.add_action_message("🚀 Simulation started!")
            self.update_simulation()
            self.start_button.config(state='disabled')
            self.pause_button.config(state='normal')

    def pause_simulation(self):
        """Pause the simulation."""
        if self.is_running:
            self.is_running = False
            self.add_action_message("⏸️ Simulation paused!")
            self.start_button.config(state='normal')
            self.pause_button.config(state='disabled')

    def reset_simulation(self):
        """Reset the simulation."""
        self.is_running = False
        self.simulation_step = 0
        self.earth.clear()
        self.agents.clear()
        self.heroes.clear()
        self.bridges.clear()
        self.mission_status = "Active"
        self.galactus_spawned = False
        self.silver_surfer_spawned = False
        
        # Clear action log
        self.action_text.config(state=tk.NORMAL)
        self.action_text.delete("1.0", tk.END)
        self.action_text.config(state=tk.DISABLED)
        
        # Regenerate population
        self.generate_initial_population()
        self.update_display()
        
        self.add_action_message("🔄 Simulation reset!")
        self.start_button.config(state='normal')
        self.pause_button.config(state='disabled')

    def on_closing(self):
        """Handle closing of the GUI window."""
        if messagebox.askokcancel("Quit", "Do you want to quit the Earth Defense simulation?"):
            self.is_running = False
            self.root.destroy()

    def run(self):
        """Run the GUI."""
        self.root.mainloop()


if __name__ == "__main__":
    """Entry point for professional GUI simulation."""
    try:
        app = ProfessionalEarthDefenseGUI()
        app.run()
    except Exception as e:
        print(f"GUI Error: {e}")
        import traceback
        traceback.print_exc()
