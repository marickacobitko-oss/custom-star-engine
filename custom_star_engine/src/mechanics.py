"""Orbital mechanics and trajectory calculations for custom star systems."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from custom_star_engine.src.decorators import log_call, validate_positive
from custom_star_engine.src.models import Planet, Star, StarSystem


def _validate_num_points(num_points: Any) -> int:
    """Validate that num_points is an integer >= 8."""
    if isinstance(num_points, bool) or not isinstance(num_points, int):
        raise TypeError(f"'num_points' must be an int, got {type(num_points).__name__}.")
    if num_points < 8:
        raise ValueError(f"'num_points' must be >= 8, got {num_points}.")
    return num_points


@validate_positive("semi_major_axis_au", strictly_positive=True)
def orbital_period_years(semi_major_axis_au: float, star_mass_solar: float = 1.0) -> float:
    """Compute orbital period in years using Kepler's third law.

    Parameters
    ----------
    semi_major_axis_au : float
        Semi-major axis in astronomical units (must be ``> 0``).
    star_mass_solar : float, optional
        Central star mass in solar masses (must be ``> 0``, default ``1.0``).

    Returns
    -------
    float
        Orbital period in Earth years.

    Raises
    ------
    TypeError
        If arguments have incompatible types.
    ValueError
        If masses or semi-major axis are non-positive or non-finite.

    Examples
    --------
    >>> round(orbital_period_years(1.0, 1.0), 4)
    1.0
    >>> round(orbital_period_years(4.0, 1.0), 4)
    8.0
    """
    if isinstance(star_mass_solar, bool) or not isinstance(star_mass_solar, (int, float)):
        raise TypeError(f"'star_mass_solar' must be a number, got {type(star_mass_solar).__name__}.")
    mass_val = float(star_mass_solar)
    if not math.isfinite(mass_val) or mass_val <= 0.0:
        raise ValueError(f"'star_mass_solar' must be > 0, got {star_mass_solar!r}.")
    a_val = float(semi_major_axis_au)
    return math.sqrt((a_val ** 3) / mass_val)


@log_call()
def compute_orbit_points(
    planet: Planet,
    num_points: int = 300,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate 3D orbital coordinates (x, y, z) in AU for a given planet.

    Parameters
    ----------
    planet : Planet
        Planet instance defining orbital parameters.
    num_points : int, optional
        Number of sample points along the orbit (must be ``>= 8``, default ``300``).

    Returns
    -------
    tuple[np.ndarray, np.ndarray, np.ndarray]
        Three 1D NumPy arrays ``(x, y, z)`` representing coordinates in AU.

    Raises
    ------
    TypeError
        If ``planet`` is not a ``Planet`` or ``num_points`` is not an ``int``.
    ValueError
        If ``num_points < 8``.

    Examples
    --------
    >>> p = Planet("TestWorld", mass_earth=1.0, semi_major_axis_au=1.0, eccentricity=0.0)
    >>> x, y, z = compute_orbit_points(p, num_points=16)
    >>> len(x) == len(y) == len(z) == 16
    True
    """
    if not isinstance(planet, Planet):
        raise TypeError(f"'planet' must be a Planet instance, got {type(planet).__name__}.")
    pts = _validate_num_points(num_points)

    a = planet.semi_major_axis_au
    e = planet.eccentricity
    inc = math.radians(planet.inclination_deg)
    phase = planet.phase_rad

    true_anomaly = np.linspace(0.0, 2.0 * math.pi, pts, endpoint=False) + phase
    radius = a * (1.0 - e ** 2) / (1.0 + e * np.cos(true_anomaly))

    x_plane = radius * np.cos(true_anomaly)
    y_plane = radius * np.sin(true_anomaly)

    x = x_plane
    y = y_plane * math.cos(inc)
    z = y_plane * math.sin(inc)
    return x, y, z


def compute_system_orbits(
    system: StarSystem,
    num_points: int = 300,
) -> dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Compute 3D orbit coordinates for every planet in a star system.

    Parameters
    ----------
    system : StarSystem
        Star system containing orbiting planets.
    num_points : int, optional
        Number of sample points per orbit (default ``300``).

    Returns
    -------
    dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]
        Mapping from planet name to ``(x, y, z)`` coordinate arrays in AU.

    Raises
    ------
    TypeError
        If ``system`` is not a ``StarSystem`` instance.

    Examples
    --------
    >>> star = Star("Solarius-V", 1.15)
    >>> p = Planet("Cinder", 1.4, 0.72, eccentricity=0.08)
    >>> sys_obj = StarSystem("TestSys", star, [p])
    >>> orbits = compute_system_orbits(sys_obj, num_points=16)
    >>> "Cinder" in orbits
    True
    """
    if not isinstance(system, StarSystem):
        raise TypeError(f"'system' must be a StarSystem instance, got {type(system).__name__}.")
    return {body.name: compute_orbit_points(body, num_points=num_points) for body in system.bodies}