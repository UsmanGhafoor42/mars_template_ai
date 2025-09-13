class Config:
    """Class representing configuration parameters for Earth Defense simulation."""

    simulation_name = "Earth Defense: Fantastic Four vs Galactus"
    min_simulation_speed = 0
    max_simulation_speed = 100
    initial_simulation_speed = (max_simulation_speed - min_simulation_speed) // 2
    world_size = 25  # Minimum 20x20 as required, using 25x25 for better gameplay

    # Hero Configuration
    hero_initial_energy = 100
    hero_energy_drain_movement = 5
    hero_energy_drain_combat = 10
    hero_energy_drain_repair = 8
    hero_energy_drain_ability = 15
    hero_energy_recharge_rate = 3

    # Bridge Configuration
    bridge_construction_time = 5
    bridge_repair_time = 3
    bridge_damage_threshold = 3
    num_bridges_required = 8

    # Silver Surfer Configuration
    silver_surfer_initial_energy = 80
    silver_surfer_energy_drain_attack = 12
    silver_surfer_energy_drain_movement = 3
    silver_surfer_retreat_threshold = 20
    silver_surfer_recovery_rate = 5

    # Galactus Configuration
    galactus_movement_delay = 3  # Moves every 3 turns
    galactus_destruction_radius = 2
    galactus_spawn_delay = 15  # Appears after 15 turns

    # Mission Configuration
    mission_success_threshold = 8  # All bridges operational
    mission_failure_threshold = 0  # Franklin captured or all heroes defeated
