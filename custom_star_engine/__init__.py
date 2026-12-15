"""Top-level package for the custom star system engine."""

from custom_star_engine.src import (
    CelestialBody,
    Planet,
    Star,
    StarSystem,
    __all__,
    build_system_from_dict,
    compute_orbit_points,
    compute_system_orbits,
    load_star_system,
    log_call,
    orbital_period_years,
    plot_star_system_3d,
    validate_positive,
)