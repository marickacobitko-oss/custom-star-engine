"""Public API exports for the custom star system engine."""

from custom_star_engine.src.decorators import log_call, validate_positive
from custom_star_engine.src.io_loader import build_system_from_dict, load_star_system
from custom_star_engine.src.mechanics import (
    compute_orbit_points,
    compute_system_orbits,
    orbital_period_years,
)
from custom_star_engine.src.models import CelestialBody, Planet, Star, StarSystem
from custom_star_engine.src.visualizer import plot_star_system_3d

__all__ = [
    "CelestialBody",
    "Planet",
    "Star",
    "StarSystem",
    "build_system_from_dict",
    "compute_orbit_points",
    "compute_system_orbits",
    "load_star_system",
    "log_call",
    "orbital_period_years",
    "plot_star_system_3d",
    "validate_positive",
]