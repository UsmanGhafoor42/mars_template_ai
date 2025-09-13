#!/usr/bin/env python3
"""
Earth Defense: Fantastic Four vs Galactus
A multi-agent simulation system for planetary defense coordination.

This simulation models the Fantastic Four's mission to protect Earth from Galactus
by constructing teleportation bridges while defending against the Silver Surfer and
Galactus' projection.

Author: Metaxoft AI Assistant
University Project: CPS7004C - Artificial Intelligence
"""

import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from controller.earth_simulator import EarthDefenseSimulator


def main():
    """Main entry point for the Earth Defense simulation."""
    print("=" * 60)
    print("EARTH DEFENSE: FANTASTIC FOUR VS GALACTUS")
    print("=" * 60)
    print()
    print("Mission Brief:")
    print("- Protect Franklin Richards from Galactus")
    print("- Complete all teleportation bridges before Earth is consumed")
    print("- Defend against Silver Surfer's sabotage attempts")
    print("- Coordinate the Fantastic Four's unique abilities")
    print()
    print("Controls:")
    print("- The simulation runs automatically")
    print("- Press Ctrl+C to stop the simulation")
    print("- Close the GUI window to exit")
    print()
    print("Starting simulation...")
    print()

    try:
        # Create and run the simulation
        simulation = EarthDefenseSimulator()
        simulation.run()
        
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user.")
    except Exception as e:
        print(f"\nError running simulation: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
