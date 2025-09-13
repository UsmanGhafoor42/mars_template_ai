# Earth Defense: Fantastic Four vs Galactus

A sophisticated multi-agent simulation system implementing the Fantastic Four's mission to protect Earth from Galactus through coordinated planetary defense operations.

## Overview

This project transforms a basic Mars simulation into an advanced Earth Defense scenario featuring:

- **Multi-Agent AI System**: Autonomous heroes, saboteurs, and cosmic entities
- **Strategic Gameplay**: Resource management, threat assessment, and coordination
- **Real-time Simulation**: Dynamic interactions between all entities
- **Advanced AI Algorithms**: A\* pathfinding, strategic decision making, and threat analysis
- **Visual Interface**: Clear representation of the battlefield with color-coded entities

## Mission Scenario

With Earth under imminent threat from the cosmic entity Galactus, humanity faces total annihilation. The Fantastic Four, acting through the Future Foundation, must coordinate a large-scale planetary defence operation to safeguard Earth. The plan involves constructing a global network of Teleportation Bridges to move the planet to a secure solar system beyond Galactus' reach.

### Key Challenges

- **Silver Surfer**: Galactus' herald seeks to sabotage the bridges
- **Galactus Projection**: Slow-moving destruction zone consuming everything
- **Resource Management**: Limited energy and coordination capabilities
- **Time Pressure**: Complete bridges before Earth is consumed
- **Protection Duty**: Keep Franklin Richards safe from capture

## System Architecture

### Core Components

1. **Earth Environment** (`model/earth.py`)

   - 25x25 grid with wrapping edges
   - Global continuity simulation
   - Threat detection and safe zone management

2. **Fantastic Four Heroes** (`model/hero.py`)

   - **Reed Richards**: Strategic planning and threat prediction
   - **Sue Storm**: Shield generation and stealth abilities
   - **Johnny Storm**: Ranged attacks and fire abilities
   - **Ben Grimm**: Physical repairs and close combat

3. **Teleportation Bridges** (`model/bridge.py`)

   - Construction sites requiring protection
   - Damage and repair mechanics
   - Operational status tracking

4. **Threats** (`model/silver_surfer.py`, `model/galactus.py`)

   - **Silver Surfer**: Sabotage specialist with retreat behavior
   - **Galactus Projection**: Destruction zone with strategic targeting

5. **Coordination Hub** (`model/future_foundation.py`)

   - Intelligence gathering and analysis
   - Resource allocation and mission status
   - Strategic coordination of heroes

6. **AI Algorithms** (`model/pathfinding.py`)
   - A\* pathfinding for optimal movement
   - Strategic decision making
   - Threat evaluation and avoidance

## Features

### Hero Abilities

- **Energy Management**: Each hero has limited energy that depletes with actions
- **Unique Powers**: Special abilities with strategic advantages
- **Collaboration**: Heroes can work together for complex tasks
- **Recharge System**: Heroes must rest when energy is depleted

### Bridge System

- **Construction Progress**: Bridges require time and protection to complete
- **Damage Mechanics**: Bridges can be damaged by threats
- **Repair System**: Heroes can repair damaged bridges
- **Operational Status**: Only operational bridges count toward mission success

### Threat Behavior

- **Silver Surfer**: Targets unprotected bridges, retreats when low on energy
- **Galactus**: Moves slowly but destroys everything in its path
- **Strategic AI**: Both threats use intelligent targeting and pathfinding

### Mission Objectives

- **Primary Goal**: Complete all teleportation bridges before Earth is consumed
- **Secondary Goal**: Protect Franklin Richards from capture
- **Failure Conditions**: Franklin captured or all bridges destroyed

## Installation & Usage

### Prerequisites

- Python 3.7 or higher
- tkinter (usually included with Python)

### Running the Simulation

```bash
# Navigate to the project directory
cd mars_template

# Run the simulation
python main.py
```

### Controls

- **Automatic**: The simulation runs automatically with AI-controlled agents
- **Stop**: Press Ctrl+C in the terminal or close the GUI window
- **Monitor**: Watch the console for mission status updates

## Configuration

Key parameters can be adjusted in `controller/config.py`:

- **World Size**: Grid dimensions (minimum 20x20)
- **Hero Energy**: Initial energy and drain rates
- **Bridge Requirements**: Number of bridges needed for success
- **Threat Timing**: When Silver Surfer and Galactus appear
- **Mission Parameters**: Success/failure thresholds

## Technical Implementation

### Design Patterns

- **Agent-Based Model**: Each entity is an autonomous agent
- **Strategy Pattern**: Different behaviors for different agent types
- **Observer Pattern**: Environment updates all agents
- **State Machine**: Agents have different states (active, recharging, etc.)

### AI Algorithms

- **A\* Pathfinding**: Optimal pathfinding avoiding obstacles
- **Strategic Decision Making**: Context-aware action selection
- **Threat Analysis**: Dynamic evaluation of danger levels
- **Resource Optimization**: Efficient allocation of hero abilities

### Performance Features

- **Efficient Grid Operations**: O(1) access with wrapping
- **Smart Pathfinding**: Avoids unnecessary computations
- **Memory Management**: Proper cleanup of destroyed agents
- **Real-time Updates**: Smooth simulation with 1-second intervals

## Educational Value

This project demonstrates several important AI concepts:

- **Multi-Agent Systems**: Coordination between autonomous agents
- **Pathfinding Algorithms**: A\* implementation with heuristics
- **Strategic AI**: Decision making under uncertainty
- **State Management**: Complex agent state transitions
- **Simulation Design**: Real-time multi-agent environments

## Future Enhancements

Potential improvements for advanced versions:

- **Reinforcement Learning**: Train agents to improve over time
- **Dynamic Difficulty**: Adaptive threat levels based on performance
- **Public Sentiment**: Resource availability affected by public opinion
- **Advanced AI**: Machine learning for threat prediction
- **Network Effects**: Bridges affect each other's efficiency

## Project Structure

```
mars_template/
├── controller/
│   ├── config.py              # Configuration parameters
│   ├── earth_simulator.py     # Main simulation controller
│   └── simulator.py           # Original Mars simulator
├── model/
│   ├── agent.py               # Base agent class
│   ├── earth.py               # Earth environment
│   ├── hero.py                # Fantastic Four heroes
│   ├── bridge.py              # Teleportation bridges
│   ├── silver_surfer.py       # Silver Surfer threat
│   ├── galactus.py            # Galactus projection
│   ├── future_foundation.py   # Coordination hub
│   ├── pathfinding.py         # AI algorithms
│   └── location.py            # Location utilities
├── view/
│   └── gui.py                 # Graphical interface
├── main.py                    # Entry point
└── README.md                  # This file
```

## Contributing

This project was developed as a university assignment demonstrating advanced AI concepts. The codebase is well-documented and modular, making it suitable for:

- **Academic Study**: Understanding multi-agent systems
- **AI Research**: Experimenting with different algorithms
- **Game Development**: Learning simulation design patterns
- **Educational Use**: Teaching AI concepts through interactive examples

## License

This project is developed for educational purposes as part of CPS7004C - Artificial Intelligence coursework.

---

**Metaxoft AI Assistant** - Transforming Mars exploration into Earth defense through advanced AI simulation.
