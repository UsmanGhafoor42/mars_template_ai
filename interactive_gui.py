#!/usr/bin/env python3
"""
Interactive Game GUI for Earth Defense simulation.
Features: No scrollbars, better layout, working action messages, and interactive elements.
"""

import sys
import os
import random
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
from datetime import datetime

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


class InteractiveGameGUI:
    """Interactive Game GUI with working action messages and better layout."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🛡️ Earth Defense: Fantastic Four vs Galactus 🚀")
        self.root.geometry("1200x800")  # Smaller size for small screens
        self.root.configure(bg='#0a0a0a')
        
        # Make window resizable
        self.root.resizable(True, True)
        self.root.minsize(800, 600)  # Minimum size
        
        # Game state
        self.simulation_step = 0
        self.earth = Earth()
        self.agents = []
        self.heroes = []
        self.bridges = []
        self.mission_status = "Active"
        self.galactus_spawned = False
        self.silver_surfer_spawned = False
        self.is_running = False
        self.last_positions = {}
        
        # Setup visual mapping
        self.setup_visual_mapping()
        
        # Create the game interface
        self.create_game_interface()
        
        # Generate initial population
        self.generate_initial_population()
        self.setup_grid()
        
        # Initialize display
        self.update_display()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("🎮 Interactive Game GUI created successfully!")

    def create_game_interface(self):
        """Create the interactive game interface with scrollable content."""
        # Create main scrollable canvas
        self.canvas = tk.Canvas(self.root, bg='#0a0a0a', highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#0a0a0a')
        
        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Top banner
        self.create_top_banner(self.scrollable_frame)
        
        # Main game area - horizontal layout
        game_area = tk.Frame(self.scrollable_frame, bg='#0a0a0a')
        game_area.pack(fill=tk.X, pady=10)
        
        # Left panel - Game grid (larger)
        self.create_game_grid(game_area)
        
        # Right panel - Information and controls
        self.create_info_panel(game_area)
        
        # Bottom panel - Action log (wider)
        self.create_action_log(self.scrollable_frame)

    def create_top_banner(self, parent):
        """Create the top banner with mission info."""
        banner_frame = tk.Frame(parent, bg='#1a1a1a', relief='raised', bd=2)
        banner_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = tk.Label(banner_frame, 
                              text="🛡️ EARTH DEFENSE: FANTASTIC FOUR vs GALACTUS 🚀", 
                              font=('Arial', 18, 'bold'), 
                              fg='#ffffff', bg='#1a1a1a')
        title_label.pack(pady=10)
        
        # Status row
        status_frame = tk.Frame(banner_frame, bg='#1a1a1a')
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Turn counter
        self.turn_label = tk.Label(status_frame, text="Turn: 0", 
                                  font=('Arial', 14, 'bold'), fg='#00ff00', bg='#1a1a1a')
        self.turn_label.pack(side=tk.LEFT)
        
        # Mission status
        self.mission_label = tk.Label(status_frame, text="Mission: Active", 
                                     font=('Arial', 14, 'bold'), fg='#ffff00', bg='#1a1a1a')
        self.mission_label.pack(side=tk.LEFT, padx=30)
        
        # Bridge progress
        self.progress_label = tk.Label(status_frame, text="Bridges: 0/8", 
                                      font=('Arial', 12), fg='#ffffff', bg='#1a1a1a')
        self.progress_label.pack(side=tk.LEFT, padx=30)
        
        # Time
        self.time_label = tk.Label(status_frame, text="Time: 00:00", 
                                  font=('Arial', 12), fg='#ffffff', bg='#1a1a1a')
        self.time_label.pack(side=tk.RIGHT)

    def create_game_grid(self, parent):
        """Create the game grid without scrollbars."""
        # Grid container
        grid_container = tk.Frame(parent, bg='#2a2a2a', relief='raised', bd=3)
        grid_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Grid title
        grid_title = tk.Label(grid_container, text="🌍 EARTH DEFENSE BATTLEFIELD", 
                             font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        grid_title.pack(pady=10)
        
        # Grid frame - fit in window without scrollbars
        grid_frame = tk.Frame(grid_container, bg='#333333')
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create a smaller grid that fits in the window (15x15 instead of 25x25)
        self.grid_size = 15
        self.grid_cells = []
        for row in range(self.grid_size):
            row_cells = []
            for col in range(self.grid_size):
                cell = tk.Button(grid_frame, width=3, height=2, 
                               bg='#333333', fg='white', relief='raised', bd=2,
                               font=('Arial', 10, 'bold'), state='disabled')
                cell.grid(row=row, column=col, padx=1, pady=1)
                row_cells.append(cell)
            self.grid_cells.append(row_cells)

    def create_info_panel(self, parent):
        """Create the information panel."""
        info_panel = tk.Frame(parent, bg='#2a2a2a', width=300, relief='raised', bd=3)
        info_panel.pack(side=tk.RIGHT, fill=tk.Y)
        info_panel.pack_propagate(False)
        
        # Legend section
        self.create_legend_section(info_panel)
        
        # Hero status section
        self.create_hero_status(info_panel)
        
        # Controls section
        self.create_controls(info_panel)

    def create_legend_section(self, parent):
        """Create the legend section."""
        legend_frame = tk.Frame(parent, bg='#2a2a2a')
        legend_frame.pack(fill=tk.X, padx=10, pady=10)
        
        legend_title = tk.Label(legend_frame, text="🎮 BATTLEFIELD LEGEND", 
                               font=('Arial', 10, 'bold'), fg='#ffffff', bg='#2a2a2a')
        legend_title.pack()
        
        # Legend items
        legend_items = [
            ("🔵 R", "Reed Richards"),
            ("🟣 S", "Sue Storm"),
            ("🔴 J", "Johnny Storm"),
            ("🟠 B", "Ben Grimm"),
            ("⚫ ★", "Silver Surfer"),
            ("🔴 G", "Galactus"),
            ("🟢 █", "Bridge"),
            ("🟢 ▢", "Site"),
            ("🟡 H", "HQ"),
            ("🟡 F", "Franklin")
        ]
        
        for symbol, name in legend_items:
            item_frame = tk.Frame(legend_frame, bg='#2a2a2a')
            item_frame.pack(fill=tk.X, pady=2)
            
            symbol_label = tk.Label(item_frame, text=symbol, font=('Arial', 10, 'bold'), 
                                   fg='#ffffff', bg='#2a2a2a', width=4)
            symbol_label.pack(side=tk.LEFT)
            
            name_label = tk.Label(item_frame, text=name, font=('Arial', 9), 
                                 fg='#ffffff', bg='#2a2a2a')
            name_label.pack(side=tk.LEFT, padx=(5, 0))

    def create_hero_status(self, parent):
        """Create hero status section."""
        hero_frame = tk.Frame(parent, bg='#2a2a2a')
        hero_frame.pack(fill=tk.X, padx=10, pady=10)
        
        hero_title = tk.Label(hero_frame, text="🦸 HERO STATUS", 
                             font=('Arial', 10, 'bold'), fg='#ffffff', bg='#2a2a2a')
        hero_title.pack()
        
        # Hero status labels
        self.hero_status_labels = {}
        heroes = ['Reed Richards', 'Sue Storm', 'Johnny Storm', 'Ben Grimm']
        colors = ['#0066cc', '#9966cc', '#cc3300', '#ff6600']
        
        for i, hero in enumerate(heroes):
            hero_status_frame = tk.Frame(hero_frame, bg='#2a2a2a')
            hero_status_frame.pack(fill=tk.X, pady=2)
            
            hero_label = tk.Label(hero_status_frame, text=f"🔵 {hero}:", 
                                 font=('Arial', 8, 'bold'), fg=colors[i], bg='#2a2a2a')
            hero_label.pack(side=tk.LEFT)
            
            status_label = tk.Label(hero_status_frame, text="Ready", 
                                   font=('Arial', 8), fg='#00ff00', bg='#2a2a2a')
            status_label.pack(side=tk.LEFT, padx=(5, 0))
            
            self.hero_status_labels[hero] = status_label

    def create_controls(self, parent):
        """Create control buttons."""
        control_frame = tk.Frame(parent, bg='#2a2a2a')
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        control_title = tk.Label(control_frame, text="🎮 GAME CONTROLS", 
                                font=('Arial', 10, 'bold'), fg='#ffffff', bg='#2a2a2a')
        control_title.pack()
        
        # Control buttons
        self.start_button = tk.Button(control_frame, text="🚀 START MISSION", 
                                     font=('Arial', 10, 'bold'), bg='#00aa00', fg='white',
                                     command=self.start_simulation, relief='raised', bd=2)
        self.start_button.pack(fill=tk.X, pady=2)
        
        self.pause_button = tk.Button(control_frame, text="⏸️ PAUSE", 
                                     font=('Arial', 10, 'bold'), bg='#ffaa00', fg='white',
                                     command=self.pause_simulation, relief='raised', bd=2, state='disabled')
        self.pause_button.pack(fill=tk.X, pady=2)
        
        self.reset_button = tk.Button(control_frame, text="🔄 RESET", 
                                     font=('Arial', 10, 'bold'), bg='#aa0000', fg='white',
                                     command=self.reset_simulation, relief='raised', bd=2)
        self.reset_button.pack(fill=tk.X, pady=2)

    def create_action_log(self, parent):
        """Create the action log with better visibility."""
        log_frame = tk.Frame(parent, bg='#1a1a1a', relief='raised', bd=3)
        log_frame.pack(fill=tk.X, pady=(10, 20))  # Changed to fill=X for scrollable content
        
        log_title = tk.Label(log_frame, text="📋 REAL-TIME ACTION LOG", 
                            font=('Arial', 14, 'bold'), fg='#ffffff', bg='#1a1a1a')
        log_title.pack(pady=15)
        
        # Action log container
        log_container = tk.Frame(log_frame, bg='#1a1a1a')
        log_container.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Make action log with fixed height for scrollable content
        self.action_text = tk.Text(log_container, height=8, width=140, 
                                  bg='#0a0a0a', fg='#00ff00', font=('Courier', 10),
                                  wrap=tk.WORD, state=tk.DISABLED, insertbackground='#00ff00')
        
        # Create scrollbar
        action_scrollbar = tk.Scrollbar(log_container, orient="vertical", command=self.action_text.yview)
        self.action_text.configure(yscrollcommand=action_scrollbar.set)
        
        # Pack with proper layout
        action_scrollbar.pack(side="right", fill="y")
        self.action_text.pack(side="left", fill="both", expand=True)
        
        # Add instruction text
        instruction_text = tk.Label(log_frame, 
                                   text="📜 Use mouse wheel or scrollbar to scroll through all content!", 
                                   font=('Arial', 10, 'bold'), fg='#ffff00', bg='#1a1a1a')
        instruction_text.pack(pady=10)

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
            self.last_positions[hero.get_name()] = location

        # Create bridge construction sites
        self.create_bridge_sites()
        
        # Add initial messages after GUI is ready
        self.root.after(100, self.add_initial_messages)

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

    def add_initial_messages(self):
        """Add initial action messages after GUI is ready."""
        self.add_action_message("🛡️ EARTH DEFENSE SIMULATION INITIALIZED")
        self.add_action_message("🎯 Mission: Protect Franklin Richards and complete all teleportation bridges")
        self.add_action_message(f"🦸 Fantastic Four deployed: {len(self.heroes)} heroes ready for combat")
        self.add_action_message(f"🌉 Bridge construction sites: {len(self.bridges)} locations secured")
        self.add_action_message("⚔️ Combat system: Heroes will fight threats with their unique powers")
        self.add_action_message("📋 Action Log: Watch for detailed hero activities and threat movements")
        self.add_action_message("⚠️ Silver Surfer will arrive at Turn 5 - be ready!")
        self.add_action_message("🔥 Galactus will appear at Turn 15 - protect Franklin!")
        self.add_action_message("🚀 Click 'START MISSION' to begin the battle!")

    def setup_grid(self):
        """Setup the visual grid."""
        # Grid is already created in create_game_grid
        pass

    def add_action_message(self, message, color='#00ff00'):
        """Add a message to the action log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"
        
        self.action_text.config(state=tk.NORMAL)
        self.action_text.insert(tk.END, full_message)
        self.action_text.see(tk.END)  # Auto-scroll to bottom
        self.action_text.config(state=tk.DISABLED)
        
        # Force update to ensure scrolling works
        self.root.update_idletasks()
        
        # Keep only last 200 messages (increased for better history)
        lines = self.action_text.get("1.0", tk.END).split('\n')
        if len(lines) > 200:
            self.action_text.config(state=tk.NORMAL)
            self.action_text.delete("1.0", f"{len(lines)-200}.0")
            self.action_text.config(state=tk.DISABLED)

    def update_display(self):
        """Update the visual display."""
        try:
            # Track hero movements and actions
            for hero in self.heroes:
                current_location = hero.get_location()
                hero_name = hero.get_name()
                if hero_name in self.last_positions:
                    last_location = self.last_positions[hero_name]
                    if current_location != last_location:
                        self.add_action_message(f"🦸 {hero_name} moved to position ({current_location.get_x()}, {current_location.get_y()})")
                        self.last_positions[hero_name] = current_location
                
                # Update hero status
                if hero.can_act():
                    status = f"Active ({hero.get_energy()}%)"
                    color = '#00ff00'
                else:
                    status = "Recharging"
                    color = '#ffaa00'
                
                if hero_name in self.hero_status_labels:
                    self.hero_status_labels[hero_name].config(text=status, fg=color)
            
            # Update grid - map 25x25 to 15x15 display
            for row in range(self.grid_size):
                for col in range(self.grid_size):
                    # Scale coordinates from 15x15 to 25x25
                    earth_row = int(row * 25 / self.grid_size)
                    earth_col = int(col * 25 / self.grid_size)
                    location = Location(earth_col, earth_row)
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
            
            # Update time
            current_time = datetime.now().strftime("%H:%M:%S")
            self.time_label.config(text=f"Time: {current_time}")
            
            # Force update
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"Display update error: {e}")

    def spawn_silver_surfer(self):
        """Spawn the Silver Surfer with detailed messaging."""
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
                self.add_action_message("⚠️ ALERT: Silver Surfer has arrived!", '#ff0000')
                self.add_action_message("🎯 Silver Surfer is targeting bridge construction sites!", '#ff0000')
                self.add_action_message("🛡️ Heroes must protect the bridges!", '#ffff00')
                break

    def spawn_galactus(self):
        """Spawn Galactus projection with detailed messaging."""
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
                self.add_action_message("🔥 CRITICAL ALERT: Galactus projection has appeared!", '#ff0000')
                self.add_action_message("💀 Galactus is moving towards Franklin Richards!", '#ff0000')
                self.add_action_message("🚨 MISSION CRITICAL: Protect Franklin at all costs!", '#ff0000')
                break

    def update_bridge_status(self):
        """Update bridge construction status with detailed messaging."""
        for bridge in self.bridges:
            if isinstance(bridge, BridgeConstructionSite):
                # Show construction progress
                progress = bridge.get_construction_percentage()
                if progress > 0 and self.simulation_step % 10 == 0:  # Every 10 turns
                    self.add_action_message(f"🔨 Bridge at ({bridge.get_location().get_x()}, {bridge.get_location().get_y()}) is {progress:.1f}% complete", '#ffff00')
                
                if bridge.is_completed():
                    location = bridge.get_location()
                    self.earth.set_agent(None, location)
                    self.agents.remove(bridge)
                    self.bridges.remove(bridge)

                    operational_bridge = TeleportationBridge(location)
                    self.earth.set_agent(operational_bridge, location)
                    self.agents.append(operational_bridge)
                    self.bridges.append(operational_bridge)
                    self.add_action_message(f"✅ Bridge completed at ({location.get_x()}, {location.get_y()})!", '#00ff00')
                    self.add_action_message("🌉 Teleportation bridge is now operational!", '#00ff00')
                    self.add_action_message("🎉 One step closer to saving Earth!", '#00ff00')

    def check_mission_status(self):
        """Check if the mission has succeeded or failed."""
        franklin_location = self.earth.get_future_foundation_hq()
        if franklin_location:
            franklin_agent = self.earth.get_agent(franklin_location)
            if franklin_agent and hasattr(franklin_agent, 'is_captured') and franklin_agent.is_captured():
                self.mission_status = "Failed - Franklin Captured"
                self.add_action_message("💀 MISSION FAILED: Franklin Richards has been captured!", '#ff0000')
                self.add_action_message("🌍 Earth is doomed! Galactus will consume our world!", '#ff0000')
                return

        operational_bridges = 0
        for bridge in self.bridges:
            if isinstance(bridge, TeleportationBridge) and bridge.is_operational():
                operational_bridges += 1

        if operational_bridges >= Config.mission_success_threshold:
            self.mission_status = "Success - Earth Saved!"
            self.add_action_message("🎉 MISSION SUCCESS: All bridges are operational!", '#00ff00')
            self.add_action_message("🌍 Earth has been saved! Teleportation sequence initiated!", '#00ff00')
            self.add_action_message("🛡️ Fantastic Four has successfully defended Earth!", '#00ff00')
        elif operational_bridges == 0:
            self.mission_status = "Failed - All Bridges Destroyed"
            self.add_action_message("💥 MISSION FAILED: All bridges have been destroyed!", '#ff0000')
            self.add_action_message("🌍 Earth cannot be teleported to safety!", '#ff0000')
        else:
            self.mission_status = f"Active - {operational_bridges}/{len(self.bridges)} Bridges Operational"

    def update_simulation(self):
        """Update the simulation state with detailed action logging."""
        if not self.is_running:
            return
            
        self.simulation_step += 1

        # Add turn message
        if self.simulation_step % 5 == 0:
            self.add_action_message(f"🔄 Turn {self.simulation_step}: Battle continues...")

        # Spawn threats at appropriate times
        if self.simulation_step == 5 and not self.silver_surfer_spawned:
            self.spawn_silver_surfer()

        if self.simulation_step == Config.galactus_spawn_delay and not self.galactus_spawned:
            self.spawn_galactus()

        # Update heroes with detailed action logging
        for hero in self.heroes:
            hero_name = hero.get_name()
            if hero.can_act():
                # Check what the hero is doing
                nearest_bridge = self.find_nearest_bridge_for_hero(hero)
                nearest_threat = self.find_nearest_threat_for_hero(hero)
                
                if nearest_threat and self.earth.get_distance(hero.get_location(), nearest_threat) <= 3:
                    # Hero is fighting
                    self.add_action_message(f"⚔️ {hero_name} is engaging in combat!", '#ff6600')
                    hero.act(self.earth)
                elif nearest_bridge and self.earth.get_distance(hero.get_location(), nearest_bridge) <= 1:
                    # Hero is working on bridge
                    self.add_action_message(f"🔨 {hero_name} is working on bridge construction!", '#00ff00')
                    hero.act(self.earth)
                else:
                    # Hero is moving
                    self.add_action_message(f"🚶 {hero_name} is moving to their objective...", '#ffff00')
                    hero.act(self.earth)
            else:
                hero.update_recharge()
                if self.simulation_step % 4 == 0:
                    self.add_action_message(f"⚡ {hero_name} is recharging energy...", '#ffaa00')

        # Update threats with detailed action logging
        for agent in self.agents:
            agent_type = agent.__class__.__name__
            if agent_type == 'SilverSurfer':
                agent.act(self.earth)
                if self.simulation_step % 3 == 0:
                    self.add_action_message("⚫ Silver Surfer is searching for bridges to sabotage!", '#ff6600')
            elif agent_type == 'GalactusProjection':
                agent.act(self.earth)
                if self.simulation_step % 4 == 0:
                    self.add_action_message("🔴 Galactus is advancing towards Franklin Richards!", '#ff0000')
            elif agent_type == 'FutureFoundationHQ':
                agent.act(self.earth)

        # Update bridge status
        self.update_bridge_status()

        # Check mission status
        self.check_mission_status()

        # Update display
        self.update_display()

        # Schedule next update
        if self.is_running:
            self.root.after(1200, self.update_simulation)

    def find_nearest_bridge_for_hero(self, hero):
        """Find the nearest bridge construction site for a hero."""
        hero_location = hero.get_location()
        nearest_bridge = None
        min_distance = float('inf')
        
        for bridge in self.bridges:
            if isinstance(bridge, BridgeConstructionSite):
                distance = self.earth.get_distance(hero_location, bridge.get_location())
                if distance < min_distance:
                    min_distance = distance
                    nearest_bridge = bridge.get_location()
        
        return nearest_bridge

    def find_nearest_threat_for_hero(self, hero):
        """Find the nearest threat for a hero."""
        hero_location = hero.get_location()
        nearest_threat = None
        min_distance = float('inf')
        
        for agent in self.agents:
            if agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection']:
                distance = self.earth.get_distance(hero_location, agent.get_location())
                if distance < min_distance:
                    min_distance = distance
                    nearest_threat = agent.get_location()
        
        return nearest_threat

    def start_simulation(self):
        """Start the simulation."""
        if not self.is_running:
            self.is_running = True
            self.add_action_message("🚀 MISSION STARTED! Fantastic Four deployed!", '#00ff00')
            self.add_action_message("🎯 Objective: Complete all bridges before Galactus arrives!", '#ffff00')
            self.add_action_message("⚔️ Heroes will now begin their mission!", '#00ff00')
            self.add_action_message("📋 Watch the action log for detailed updates!", '#00ff00')
            self.add_action_message("🔄 Simulation is now running - watch the action log!", '#00ff00')
            self.update_simulation()
            self.start_button.config(state='disabled')
            self.pause_button.config(state='normal')

    def pause_simulation(self):
        """Pause the simulation."""
        if self.is_running:
            self.is_running = False
            self.add_action_message("⏸️ Mission paused!", '#ffaa00')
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
        self.last_positions.clear()
        
        # Clear action log
        self.action_text.config(state=tk.NORMAL)
        self.action_text.delete("1.0", tk.END)
        self.action_text.config(state=tk.DISABLED)
        
        # Regenerate population
        self.generate_initial_population()
        self.update_display()
        
        self.add_action_message("🔄 Mission reset! New battlefield generated!", '#ffaa00')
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
    """Entry point for interactive game GUI simulation."""
    try:
        app = InteractiveGameGUI()
        app.run()
    except Exception as e:
        print(f"GUI Error: {e}")
        import traceback
        traceback.print_exc()
