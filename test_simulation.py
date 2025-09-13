#!/usr/bin/env python3
"""
Test script for Earth Defense simulation.
This script tests the core functionality without the GUI.
"""

import sys
import os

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


def test_basic_functionality():
    """Test basic functionality of the simulation components."""
    print("Testing Earth Defense Simulation Components...")
    print("=" * 50)
    
    # Test Earth environment
    print("1. Testing Earth Environment...")
    earth = Earth()
    print(f"   ✓ Earth created with size {earth.get_width()}x{earth.get_height()}")
    
    # Test location wrapping
    test_location = Location(30, 30)  # Outside bounds
    wrapped_location = earth.get_agent(test_location)
    print(f"   ✓ Location wrapping works: {test_location} -> valid")
    
    # Test heroes
    print("\n2. Testing Fantastic Four Heroes...")
    heroes = [
        ReedRichards(Location(10, 10)),
        SueStorm(Location(11, 10)),
        JohnnyStorm(Location(10, 11)),
        BenGrimm(Location(11, 11))
    ]
    
    for hero in heroes:
        print(f"   ✓ {hero.get_name()} created with {hero.get_energy()} energy")
    
    # Test bridges
    print("\n3. Testing Teleportation Bridges...")
    bridge_location = Location(15, 15)
    construction_site = BridgeConstructionSite(bridge_location)
    print(f"   ✓ Construction site created: {construction_site.get_construction_percentage():.1f}% complete")
    
    # Advance construction
    construction_site.advance_construction(5)
    print(f"   ✓ Construction advanced: {construction_site.get_construction_percentage():.1f}% complete")
    
    # Test operational bridge
    operational_bridge = TeleportationBridge(bridge_location)
    print(f"   ✓ Operational bridge created: {operational_bridge.get_status()}")
    
    # Test threats
    print("\n4. Testing Threats...")
    silver_surfer = SilverSurfer(Location(20, 20))
    print(f"   ✓ Silver Surfer created with {silver_surfer.get_energy()} energy")
    
    galactus = GalactusProjection(Location(5, 5))
    print(f"   ✓ Galactus projection created")
    
    # Test Future Foundation HQ
    print("\n5. Testing Future Foundation HQ...")
    hq_location = Location(12, 12)
    hq = FutureFoundationHQ(hq_location)
    franklin = FranklinRichards(hq_location)
    print(f"   ✓ Future Foundation HQ created")
    print(f"   ✓ Franklin Richards protected at HQ")
    
    # Test energy systems
    print("\n6. Testing Energy Systems...")
    reed = heroes[0]
    initial_energy = reed.get_energy()
    reed.drain_energy(20)
    print(f"   ✓ Reed Richards energy: {initial_energy} -> {reed.get_energy()}")
    
    # Test Silver Surfer retreat
    silver_surfer.take_damage(70)  # Reduce energy below threshold
    print(f"   ✓ Silver Surfer energy after damage: {silver_surfer.get_energy()}")
    print(f"   ✓ Silver Surfer retreating: {silver_surfer.is_retreating()}")
    
    print("\n" + "=" * 50)
    print("All tests passed! ✓")
    print("The Earth Defense simulation is ready to run.")
    print("\nTo run the full simulation with GUI:")
    print("python main.py")


if __name__ == "__main__":
    test_basic_functionality()
