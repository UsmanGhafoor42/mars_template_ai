#!/usr/bin/env python3
"""
Realistic Earth Defense Game - Interactive Combat Simulation
Features: Real battles, hero powers, team fighting, detailed action log, and immersive UI
"""

import sys
import os
import random
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
from datetime import datetime
import math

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


class CombatSystem:
    """Handles realistic combat between heroes and threats."""
    
    def __init__(self):
        self.combat_log = []
    
    def hero_attack_threat(self, hero, threat, earth):
        """Hero attacks a threat with their unique powers."""
        hero_name = hero.get_name()
        threat_name = threat.__class__.__name__
        
        # Calculate damage based on hero type and energy
        base_damage = hero.get_energy() // 10
        power_multiplier = self.get_power_multiplier(hero_name)
        damage = int(base_damage * power_multiplier)
        
        # Apply damage to threat
        if hasattr(threat, 'take_damage'):
            threat.take_damage(damage)
            success = True
        else:
            success = False
        
        # Create combat message
        power_description = self.get_power_description(hero_name)
        if success:
            message = f"⚔️ {hero_name} uses {power_description} on {threat_name} for {damage} damage!"
            color = '#00ff00'
        else:
            message = f"🛡️ {hero_name} uses {power_description} but {threat_name} resists!"
            color = '#ffaa00'
        
        return message, color, damage
    
    def get_power_multiplier(self, hero_name):
        """Get power multiplier for each hero."""
        multipliers = {
            'Reed Richards': 1.2,  # Elasticity and intelligence
            'Sue Storm': 1.5,      # Force fields are powerful
            'Johnny Storm': 1.8,   # Fire is destructive
            'Ben Grimm': 2.0      # Super strength
        }
        return multipliers.get(hero_name, 1.0)
    
    def get_power_description(self, hero_name):
        """Get power description for each hero."""
        powers = {
            'Reed Richards': "Elastic Stretch Attack",
            'Sue Storm': "Force Field Blast",
            'Johnny Storm': "Nova Flame",
            'Ben Grimm': "Thing Smash"
        }
        return powers.get(hero_name, "Basic Attack")


class RealisticEarthDefense:
    """Realistic Earth Defense Game with combat and team mechanics."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🛡️ EARTH DEFENSE: REALISTIC COMBAT SIMULATION 🚀")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#0a0a0a')
        
        # Game state
        self.simulation_step = 0
        self.earth = Earth()
        self.agents = []
        self.heroes = []
        self.bridges = []
        self.threats = []
        self.mission_status = "Active"
        self.galactus_spawned = False
        self.silver_surfer_spawned = False
        self.is_running = False
        self.last_positions = {}
        self.combat_system = CombatSystem()
        
        # Combat statistics
        self.hero_stats = {
            'Reed Richards': {'attacks': 0, 'damage_dealt': 0, 'bridges_built': 0},
            'Sue Storm': {'attacks': 0, 'damage_dealt': 0, 'bridges_built': 0},
            'Johnny Storm': {'attacks': 0, 'damage_dealt': 0, 'bridges_built': 0},
            'Ben Grimm': {'attacks': 0, 'damage_dealt': 0, 'bridges_built': 0}
        }
        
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
        
        print("🎮 Realistic Earth Defense Game created successfully!")

    def create_game_interface(self):
        """Create the realistic game interface."""
        # Main container
        main_container = tk.Frame(self.root, bg='#0a0a0a')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top banner with mission info
        self.create_mission_banner(main_container)
        
        # Main game area
        game_area = tk.Frame(main_container, bg='#0a0a0a')
        game_area.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Left panel - Battlefield
        self.create_battlefield(game_area)
        
        # Right panel - Combat info and controls
        self.create_combat_panel(game_area)
        
        # Bottom panel - Detailed action log
        self.create_action_log(main_container)

    def create_mission_banner(self, parent):
        """Create the mission banner."""
        banner_frame = tk.Frame(parent, bg='#1a1a1a', relief='raised', bd=3)
        banner_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = tk.Label(banner_frame, 
                              text="🛡️ EARTH DEFENSE: FANTASTIC FOUR vs GALACTUS 🚀", 
                              font=('Arial', 20, 'bold'), 
                              fg='#ffffff', bg='#1a1a1a')
        title_label.pack(pady=15)
        
        # Status row
        status_frame = tk.Frame(banner_frame, bg='#1a1a1a')
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # Turn counter
        self.turn_label = tk.Label(status_frame, text="Turn: 0", 
                                  font=('Arial', 16, 'bold'), fg='#00ff00', bg='#1a1a1a')
        self.turn_label.pack(side=tk.LEFT)
        
        # Mission status
        self.mission_label = tk.Label(status_frame, text="Mission: Active", 
                                     font=('Arial', 16, 'bold'), fg='#ffff00', bg='#1a1a1a')
        self.mission_label.pack(side=tk.LEFT, padx=40)
        
        # Bridge progress
        self.progress_label = tk.Label(status_frame, text="Bridges: 0/8", 
                                      font=('Arial', 14), fg='#ffffff', bg='#1a1a1a')
        self.progress_label.pack(side=tk.LEFT, padx=40)
        
        # Combat stats
        self.combat_label = tk.Label(status_frame, text="Combat: Ready", 
                                    font=('Arial', 14), fg='#ff6600', bg='#1a1a1a')
        self.combat_label.pack(side=tk.RIGHT)

    def create_battlefield(self, parent):
        """Create the battlefield grid."""
        battlefield_frame = tk.Frame(parent, bg='#2a2a2a', relief='raised', bd=3)
        battlefield_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Battlefield title
        battlefield_title = tk.Label(battlefield_frame, text="🌍 EARTH BATTLEFIELD", 
                                    font=('Arial', 14, 'bold'), fg='#ffffff', bg='#2a2a2a')
        battlefield_title.pack(pady=15)
        
        # Grid frame
        grid_frame = tk.Frame(battlefield_frame, bg='#333333')
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Create battlefield grid (20x20 for better visibility)
        self.grid_size = 20
        self.grid_cells = []
        for row in range(self.grid_size):
            row_cells = []
            for col in range(self.grid_size):
                cell = tk.Button(grid_frame, width=2, height=1, 
                               bg='#333333', fg='white', relief='raised', bd=1,
                               font=('Arial', 8, 'bold'), state='disabled')
                cell.grid(row=row, column=col, padx=0, pady=0)
                row_cells.append(cell)
            self.grid_cells.append(row_cells)

    def create_combat_panel(self, parent):
        """Create the combat information panel with scrollbar."""
        # Main panel frame
        combat_panel = tk.Frame(parent, bg='#2a2a2a', width=350, relief='raised', bd=3)
        combat_panel.pack(side=tk.RIGHT, fill=tk.Y)
        combat_panel.pack_propagate(False)
        
        # Create canvas and scrollbar for scrollable content
        canvas = tk.Canvas(combat_panel, bg='#2a2a2a', highlightthickness=0)
        scrollbar = tk.Scrollbar(combat_panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2a2a2a')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Hero status section
        self.create_hero_status(scrollable_frame)
        
        # Combat stats section
        self.create_combat_stats(scrollable_frame)
        
        # Legend section
        self.create_legend_section(scrollable_frame)
        
        # Controls section
        self.create_controls(scrollable_frame)
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def create_hero_status(self, parent):
        """Create detailed hero status section."""
        hero_frame = tk.Frame(parent, bg='#2a2a2a')
        hero_frame.pack(fill=tk.X, padx=15, pady=15)
        
        hero_title = tk.Label(hero_frame, text="🦸 FANTASTIC FOUR STATUS", 
                             font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        hero_title.pack()
        
        # Hero status labels
        self.hero_status_labels = {}
        self.hero_energy_bars = {}
        heroes = [
            ('Reed Richards', '#0066cc', '🧠'),
            ('Sue Storm', '#9966cc', '🛡️'),
            ('Johnny Storm', '#cc3300', '🔥'),
            ('Ben Grimm', '#ff6600', '💪')
        ]
        
        for hero_name, color, emoji in heroes:
            hero_status_frame = tk.Frame(hero_frame, bg='#2a2a2a')
            hero_status_frame.pack(fill=tk.X, pady=5)
            
            # Hero name and emoji
            hero_label = tk.Label(hero_status_frame, text=f"{emoji} {hero_name}:", 
                                 font=('Arial', 10, 'bold'), fg=color, bg='#2a2a2a')
            hero_label.pack(side=tk.LEFT)
            
            # Energy bar
            energy_frame = tk.Frame(hero_status_frame, bg='#2a2a2a')
            energy_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
            
            energy_bar = tk.Canvas(energy_frame, height=15, bg='#333333', highlightthickness=0)
            energy_bar.pack(fill=tk.X)
            
            self.hero_energy_bars[hero_name] = energy_bar
            
            # Status text
            status_label = tk.Label(hero_status_frame, text="Ready", 
                                   font=('Arial', 9), fg='#00ff00', bg='#2a2a2a')
            status_label.pack(side=tk.RIGHT, padx=(5, 0))
            
            self.hero_status_labels[hero_name] = status_label

    def create_combat_stats(self, parent):
        """Create combat statistics section."""
        stats_frame = tk.Frame(parent, bg='#2a2a2a')
        stats_frame.pack(fill=tk.X, padx=15, pady=15)
        
        stats_title = tk.Label(stats_frame, text="⚔️ COMBAT STATISTICS", 
                              font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        stats_title.pack()
        
        # Combat stats labels
        self.combat_stats_labels = {}
        stats = ['Total Attacks', 'Damage Dealt', 'Bridges Built', 'Threats Defeated']
        
        for stat in stats:
            stat_frame = tk.Frame(stats_frame, bg='#2a2a2a')
            stat_frame.pack(fill=tk.X, pady=2)
            
            stat_label = tk.Label(stat_frame, text=f"{stat}:", 
                                 font=('Arial', 9), fg='#ffffff', bg='#2a2a2a')
            stat_label.pack(side=tk.LEFT)
            
            value_label = tk.Label(stat_frame, text="0", 
                                  font=('Arial', 9, 'bold'), fg='#00ff00', bg='#2a2a2a')
            value_label.pack(side=tk.RIGHT)
            
            self.combat_stats_labels[stat] = value_label

    def create_legend_section(self, parent):
        """Create the legend section."""
        legend_frame = tk.Frame(parent, bg='#2a2a2a')
        legend_frame.pack(fill=tk.X, padx=15, pady=15)
        
        legend_title = tk.Label(legend_frame, text="🎮 BATTLEFIELD LEGEND", 
                               font=('Arial', 12, 'bold'), fg='#ffffff', bg='#2a2a2a')
        legend_title.pack()
        
        # Legend items with better descriptions
        legend_items = [
            ("🧠 R", "Reed Richards - Elasticity"),
            ("🛡️ S", "Sue Storm - Force Fields"),
            ("🔥 J", "Johnny Storm - Fire"),
            ("💪 B", "Ben Grimm - Super Strength"),
            ("⚫ ★", "Silver Surfer - Saboteur"),
            ("🔴 G", "Galactus - Destroyer"),
            ("🟢 █", "Operational Bridge"),
            ("🟢 ▢", "Bridge Site"),
            ("🟡 H", "HQ - Command Center"),
            ("🟡 F", "Franklin - Protected")
        ]
        
        for symbol, name in legend_items:
            item_frame = tk.Frame(legend_frame, bg='#2a2a2a')
            item_frame.pack(fill=tk.X, pady=2)
            
            symbol_label = tk.Label(item_frame, text=symbol, font=('Arial', 10, 'bold'), 
                                   fg='#ffffff', bg='#2a2a2a', width=6)
            symbol_label.pack(side=tk.LEFT)
            
            name_label = tk.Label(item_frame, text=name, font=('Arial', 9), 
                                 fg='#ffffff', bg='#2a2a2a')
            name_label.pack(side=tk.LEFT, padx=(5, 0))

    def create_controls(self, parent):
        """Create control buttons."""
        control_frame = tk.Frame(parent, bg='#2a2a2a')
        control_frame.pack(fill=tk.X, padx=15, pady=20)
        
        control_title = tk.Label(control_frame, text="🎮 MISSION CONTROLS", 
                                font=('Arial', 16, 'bold'), fg='#ffffff', bg='#2a2a2a')
        control_title.pack(pady=(0, 15))
        
        # Control buttons - make them bigger and more visible
        self.start_button = tk.Button(control_frame, text="🚀 START MISSION", 
                                     font=('Arial', 16, 'bold'), bg='#00aa00', fg='white',
                                     command=self.start_simulation, relief='raised', bd=4,
                                     height=3, width=25)
        self.start_button.pack(fill=tk.X, pady=8)
        
        self.pause_button = tk.Button(control_frame, text="⏸️ PAUSE", 
                                    font=('Arial', 16, 'bold'), bg='#ffaa00', fg='white',
                                    command=self.pause_simulation, relief='raised', bd=4, 
                                    state='disabled', height=3, width=25)
        self.pause_button.pack(fill=tk.X, pady=8)
        
        self.reset_button = tk.Button(control_frame, text="🔄 RESET", 
                                    font=('Arial', 16, 'bold'), bg='#aa0000', fg='white',
                                    command=self.reset_simulation, relief='raised', bd=4,
                                    height=3, width=25)
        self.reset_button.pack(fill=tk.X, pady=8)
        
        # Add instruction text
        instruction_text = tk.Label(control_frame, 
                                   text="Scroll down to see all controls!\nUse mouse wheel or scrollbar.", 
                                   font=('Arial', 10), fg='#ffff00', bg='#2a2a2a',
                                   wraplength=300)
        instruction_text.pack(pady=10)

    def create_action_log(self, parent):
        """Create the detailed action log."""
        log_frame = tk.Frame(parent, bg='#1a1a1a', relief='raised', bd=3)
        log_frame.pack(fill=tk.X, pady=(10, 0))
        
        log_title = tk.Label(log_frame, text="📋 REAL-TIME COMBAT LOG", 
                            font=('Arial', 14, 'bold'), fg='#ffffff', bg='#1a1a1a')
        log_title.pack(pady=15)
        
        # Action log
        log_container = tk.Frame(log_frame, bg='#1a1a1a')
        log_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        self.action_text = tk.Text(log_container, height=8, width=140, 
                                  bg='#0a0a0a', fg='#00ff00', font=('Courier', 10),
                                  wrap=tk.WORD, state=tk.DISABLED, insertbackground='#00ff00')
        action_scrollbar = tk.Scrollbar(log_container, orient="vertical", command=self.action_text.yview)
        self.action_text.configure(yscrollcommand=action_scrollbar.set)
        
        action_scrollbar.pack(side="right", fill="y")
        self.action_text.pack(side="left", fill="both", expand=True)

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
        """Generate the initial population with better positioning."""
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

        # Create Fantastic Four heroes in defensive positions
        hero_locations = [
            Location(centre_x - 3, centre_y - 3),  # Reed Richards
            Location(centre_x + 3, centre_y - 3),  # Sue Storm
            Location(centre_x - 3, centre_y + 3),   # Johnny Storm
            Location(centre_x + 3, centre_y + 3)    # Ben Grimm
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
        """Create bridge construction sites with better distribution."""
        # Create bridges in a pattern that's easier to defend
        bridge_positions = [
            (8, 8), (12, 8), (16, 8), (20, 8),
            (8, 12), (16, 12), (20, 12),
            (8, 16), (12, 16), (16, 16), (20, 16),
            (8, 20), (12, 20), (16, 20), (20, 20)
        ]

        # Select 8 bridges as requested
        selected_positions = random.sample(bridge_positions, min(8, Config.num_bridges_required))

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
        # Grid is already created in create_battlefield
        pass

    def add_initial_messages(self):
        """Add initial action messages after GUI is ready."""
        self.add_action_message("🛡️ EARTH DEFENSE SIMULATION INITIALIZED")
        self.add_action_message("🎯 Mission: Protect Franklin Richards and complete all teleportation bridges")
        self.add_action_message(f"🦸 Fantastic Four deployed: {len(self.heroes)} heroes ready for combat")
        self.add_action_message(f"🌉 Bridge construction sites: {len(self.bridges)} locations secured")
        self.add_action_message("⚔️ Combat system: Heroes will fight threats with their unique powers")
        self.add_action_message("🚀 Click 'START MISSION' button in the right panel to begin the battle!")
        self.add_action_message("🎮 Look for the green 'START MISSION' button in the Mission Controls section!")

    def add_action_message(self, message, color='#00ff00'):
        """Add a message to the action log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"
        
        self.action_text.config(state=tk.NORMAL)
        self.action_text.insert(tk.END, full_message)
        self.action_text.see(tk.END)
        self.action_text.config(state=tk.DISABLED)
        
        # Keep only last 150 messages
        lines = self.action_text.get("1.0", tk.END).split('\n')
        if len(lines) > 150:
            self.action_text.config(state=tk.NORMAL)
            self.action_text.delete("1.0", f"{len(lines)-150}.0")
            self.action_text.config(state=tk.DISABLED)

    def update_display(self):
        """Update the visual display with combat information."""
        try:
            # Update hero status and energy bars
            for hero in self.heroes:
                hero_name = hero.get_name()
                current_location = hero.get_location()
                
                # Update energy bar
                if hero_name in self.hero_energy_bars:
                    energy = hero.get_energy()
                    energy_bar = self.hero_energy_bars[hero_name]
                    energy_bar.delete("all")
                    
                    # Draw energy bar
                    bar_width = 100
                    bar_height = 15
                    fill_width = int((energy / 100) * bar_width)
                    
                    # Background
                    energy_bar.create_rectangle(0, 0, bar_width, bar_height, fill='#333333', outline='#666666')
                    # Energy fill
                    if energy > 60:
                        fill_color = '#00ff00'
                    elif energy > 30:
                        fill_color = '#ffaa00'
                    else:
                        fill_color = '#ff0000'
                    
                    energy_bar.create_rectangle(0, 0, fill_width, bar_height, fill=fill_color, outline='')
                    energy_bar.create_text(bar_width//2, bar_height//2, text=f"{energy}%", 
                                         fill='white', font=('Arial', 8, 'bold'))
                
                # Update status text
                if hero_name in self.hero_status_labels:
                    if hero.can_act():
                        status = "Ready for Combat"
                        color = '#00ff00'
                    else:
                        status = "Recharging"
                        color = '#ffaa00'
                    
                    self.hero_status_labels[hero_name].config(text=status, fg=color)
                
                # Track movements
                if hero_name in self.last_positions:
                    last_location = self.last_positions[hero_name]
                    if current_location != last_location:
                        self.add_action_message(f"🦸 {hero_name} moved to position ({current_location.get_x()}, {current_location.get_y()})")
                        self.last_positions[hero_name] = current_location
            
            # Update grid - map 25x25 to 20x20 display
            for row in range(self.grid_size):
                for col in range(self.grid_size):
                    # Scale coordinates from 20x20 to 25x25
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
            
            # Update status labels
            self.turn_label.config(text=f"Turn: {self.simulation_step}")
            self.mission_label.config(text=f"Mission: {self.mission_status}")
            
            # Update progress
            operational_bridges = sum(1 for bridge in self.bridges 
                                    if isinstance(bridge, TeleportationBridge) and bridge.is_operational())
            self.progress_label.config(text=f"Bridges: {operational_bridges}/{len(self.bridges)}")
            
            # Update combat stats
            total_attacks = sum(stats['attacks'] for stats in self.hero_stats.values())
            total_damage = sum(stats['damage_dealt'] for stats in self.hero_stats.values())
            total_bridges = sum(stats['bridges_built'] for stats in self.hero_stats.values())
            
            self.combat_stats_labels['Total Attacks'].config(text=str(total_attacks))
            self.combat_stats_labels['Damage Dealt'].config(text=str(total_damage))
            self.combat_stats_labels['Bridges Built'].config(text=str(total_bridges))
            
            # Update combat status
            if len(self.threats) > 0:
                self.combat_label.config(text=f"Combat: {len(self.threats)} threats")
            else:
                self.combat_label.config(text="Combat: Clear")
            
            # Force update
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"Display update error: {e}")

    def spawn_silver_surfer(self):
        """Spawn the Silver Surfer with combat messaging."""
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
                self.threats.append(silver_surfer)
                self.silver_surfer_spawned = True
                self.add_action_message("⚠️ ALERT: Silver Surfer has arrived!", '#ff0000')
                self.add_action_message("🎯 Silver Surfer is targeting bridge construction sites!", '#ff0000')
                self.add_action_message("⚔️ Heroes must engage and protect the bridges!", '#ffff00')
                break

    def spawn_galactus(self):
        """Spawn Galactus projection with combat messaging."""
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
                self.threats.append(galactus)
                self.galactus_spawned = True
                self.add_action_message("🔥 CRITICAL ALERT: Galactus projection has appeared!", '#ff0000')
                self.add_action_message("💀 Galactus is moving towards Franklin Richards!", '#ff0000')
                self.add_action_message("🚨 MISSION CRITICAL: All heroes must defend Franklin!", '#ff0000')
                break

    def update_bridge_status(self):
        """Update bridge construction status with detailed messaging."""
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
                    self.add_action_message(f"✅ Bridge completed at ({location.get_x()}, {location.get_y()})!", '#00ff00')
                    self.add_action_message("🌉 Teleportation bridge is now operational!", '#00ff00')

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

        if operational_bridges >= len(self.bridges) * 0.8:  # 80% of bridges operational
            self.mission_status = "Success - Earth Saved!"
            self.add_action_message("🎉 MISSION SUCCESS: Most bridges are operational!", '#00ff00')
            self.add_action_message("🌍 Earth has been saved! Teleportation sequence initiated!", '#00ff00')
            self.add_action_message("🛡️ Fantastic Four has successfully defended Earth!", '#00ff00')
        elif operational_bridges == 0:
            self.mission_status = "Failed - All Bridges Destroyed"
            self.add_action_message("💥 MISSION FAILED: All bridges have been destroyed!", '#ff0000')
            self.add_action_message("🌍 Earth cannot be teleported to safety!", '#ff0000')
        else:
            self.mission_status = f"Active - {operational_bridges}/{len(self.bridges)} Bridges Operational"

    def update_simulation(self):
        """Update the simulation state with realistic combat."""
        if not self.is_running:
            return
            
        self.simulation_step += 1

        # Add turn message
        if self.simulation_step % 5 == 0:
            self.add_action_message(f"🔄 Turn {self.simulation_step}: Battle continues...")

        # Spawn threats at appropriate times
        if self.simulation_step == 8 and not self.silver_surfer_spawned:
            self.spawn_silver_surfer()

        if self.simulation_step == Config.galactus_spawn_delay and not self.galactus_spawned:
            self.spawn_galactus()

        # Update heroes with combat actions
        for hero in self.heroes:
            if hero.can_act():
                # Check for nearby threats to attack
                nearby_threats = self.find_nearby_threats(hero)
                if nearby_threats:
                    # Attack the nearest threat
                    target = nearby_threats[0]
                    message, color, damage = self.combat_system.hero_attack_threat(hero, target, self.earth)
                    self.add_action_message(message, color)
                    
                    # Update stats
                    hero_name = hero.get_name()
                    self.hero_stats[hero_name]['attacks'] += 1
                    self.hero_stats[hero_name]['damage_dealt'] += damage
                else:
                    # No threats nearby, work on bridges
                    hero.act(self.earth)
                    if self.simulation_step % 3 == 0:
                        self.add_action_message(f"🦸 {hero.get_name()} is working on bridge construction...")
            else:
                hero.update_recharge()
                if self.simulation_step % 4 == 0:
                    self.add_action_message(f"⚡ {hero.get_name()} is recharging energy...")

        # Update threats
        for agent in self.agents:
            if agent.__class__.__name__ in ['SilverSurfer', 'GalactusProjection', 'FutureFoundationHQ']:
                agent.act(self.earth)
                
                # Add threat action messages
                if agent.__class__.__name__ == 'SilverSurfer' and self.simulation_step % 3 == 0:
                    self.add_action_message("⚫ Silver Surfer is searching for bridges to sabotage!", '#ff6600')
                elif agent.__class__.__name__ == 'GalactusProjection' and self.simulation_step % 4 == 0:
                    self.add_action_message("🔴 Galactus is advancing towards Franklin Richards!", '#ff0000')

        # Update bridge status
        self.update_bridge_status()

        # Check mission status
        self.check_mission_status()

        # Update display
        self.update_display()

        # Schedule next update
        if self.is_running:
            self.root.after(1200, self.update_simulation)

    def find_nearby_threats(self, hero):
        """Find threats near a hero for combat."""
        hero_location = hero.get_location()
        nearby_threats = []
        
        for threat in self.threats:
            threat_location = threat.get_location()
            distance = self.earth.calculate_distance(hero_location, threat_location)
            if distance <= 3:  # Within combat range
                nearby_threats.append(threat)
        
        return nearby_threats

    def start_simulation(self):
        """Start the simulation."""
        if not self.is_running:
            self.is_running = True
            self.add_action_message("🚀 MISSION STARTED! Fantastic Four deployed!", '#00ff00')
            self.add_action_message("🎯 Objective: Complete bridges and defend against threats!", '#ffff00')
            self.add_action_message("⚔️ Combat system activated - heroes will fight with their powers!", '#00ff00')
            self.add_action_message("🔄 Simulation is now running - watch the combat log!", '#00ff00')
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
        self.threats.clear()
        self.mission_status = "Active"
        self.galactus_spawned = False
        self.silver_surfer_spawned = False
        self.last_positions.clear()
        
        # Reset combat stats
        for hero_name in self.hero_stats:
            self.hero_stats[hero_name] = {'attacks': 0, 'damage_dealt': 0, 'bridges_built': 0}
        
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
    """Entry point for realistic Earth Defense game."""
    try:
        app = RealisticEarthDefense()
        app.run()
    except Exception as e:
        print(f"GUI Error: {e}")
        import traceback
        traceback.print_exc()
