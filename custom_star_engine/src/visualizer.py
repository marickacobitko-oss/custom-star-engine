"""3D visualization helpers for custom star systems using Matplotlib."""

from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

from custom_star_engine.src.decorators import log_call
from custom_star_engine.src.mechanics import compute_system_orbits
from custom_star_engine.src.models import StarSystem


def _validate_positive_int(value: Any, name: str, min_value: int = 1) -> int:
    """Validate that value is an integer >= min_value."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"'{name}' must be an int, got {type(value).__name__}.")
    if value < min_value:
        raise ValueError(f"'{name}' must be >= {min_value}, got {value}.")
    return value


@log_call()
def plot_star_system_3d(
    system: StarSystem,
    num_points: int = 300,
    figsize: tuple[float, float] = (8.0, 7.0),
    show_labels: bool = True,
) -> tuple[plt.Figure, Axes3D]:
    """Create a 3D Matplotlib figure showing the central star and planet orbits.

    Parameters
    ----------
    system : StarSystem
        Star system to visualize.
    num_points : int, optional
        Number of trajectory points per orbit (must be ``>= 8``, default ``300``).
    figsize : tuple[float, float], optional
        Figure dimensions ``(width, height)`` in inches (default ``(8.0, 7.0)``).
    show_labels : bool, optional
        Whether to display body name annotations in 3D space (default ``True``).

    Returns
    -------
    tuple[plt.Figure, Axes3D]
        Created Matplotlib figure and 3D axes.

    Raises
    ------
    TypeError
        If ``system`` is not a ``StarSystem`` or ``figsize`` is invalid.
    ValueError
        If ``num_points`` or ``figsize`` dimensions are out of range.

    Examples
    --------
    >>> import matplotlib
    >>> matplotlib.use("Agg")
    >>> from custom_star_engine.src.models import Star, Planet
    >>> star = Star("Solarius-V", 1.15, radius_visual=0.18, color="#FDB813")
    >>> planet = Planet("Cinder", mass_earth=1.4, semi_major_axis_au=0.72, inclination_deg=5.0)
    >>> sys_obj = StarSystem("Aethelgard", star, [planet])
    >>> fig, ax = plot_star_system_3d(sys_obj, num_points=24, show_labels=False)
    >>> plt.close(fig)
    """
    if not isinstance(system, StarSystem):
        raise TypeError(f"'system' must be a StarSystem instance, got {type(system).__name__}.")
    if not isinstance(figsize, tuple) or len(figsize) != 2:
        raise TypeError("'figsize' must be a 2-tuple of (width, height).")
    for dim in figsize:
        if isinstance(dim, bool) or not isinstance(dim, (int, float)) or not np.isfinite(dim) or dim <= 0:
            raise ValueError(f"Each dimension in 'figsize' must be a finite number > 0, got {dim!r}.")

    pts = _validate_positive_int(num_points, "num_points", min_value=8)
    orbits = compute_system_orbits(system, num_points=pts)

    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection="3d")

    star_marker_size = max(80.0, float(system.star.radius_visual) * 900.0)
    ax.scatter(
        [0.0],
        [0.0],
        [0.0],
        s=star_marker_size,
        c=system.star.color,
        edgecolors="none",
        label=f"Star: {system.star.name}",
    )
    if show_labels:
        ax.text(0.0, 0.0, 0.0, f" {system.star.name}", color=system.star.color)

    for planet in system.bodies:
        x, y, z = orbits[planet.name]
        ax.plot(x, y, z, color=planet.color, linewidth=1.6, label=planet.name)
        ax.scatter([x[0]], [y[0]], [z[0]], color=planet.color, s=36)
        if show_labels:
            ax.text(float(x[0]), float(y[0]), float(z[0]), f" {planet.name}", color=planet.color)

    ax.set_title(f"{system.system_name} ({system.theme})")
    ax.set_xlabel("X [AU]")
    ax.set_ylabel("Y [AU]")
    ax.set_zlabel("Z [AU]")
    ax.legend(loc="best")
    fig.tight_layout()
    return fig, ax