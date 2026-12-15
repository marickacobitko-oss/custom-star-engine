"""Domain models for stars, planets, and custom star systems."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any


def _validate_non_empty_str(value: Any, field_name: str) -> str:
    """Validate that value is a non-empty string."""
    if not isinstance(value, str):
        raise TypeError(f"'{field_name}' must be a string, got {type(value).__name__}.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"'{field_name}' must not be empty.")
    return cleaned


def _validate_finite_float(value: Any, field_name: str) -> float:
    """Validate that value is a finite real number and convert to float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"'{field_name}' must be a number, got {type(value).__name__}.")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"'{field_name}' must be finite, got {value!r}.")
    return num


def _validate_positive_float(value: Any, field_name: str) -> float:
    """Validate that value is a finite float strictly greater than 0."""
    num = _validate_finite_float(value, field_name)
    if num <= 0.0:
        raise ValueError(f"'{field_name}' must be > 0, got {num!r}.")
    return num


def _validate_hex_color(value: Any, field_name: str = "color") -> str:
    """Validate and normalize a CSS hex color string."""
    color = _validate_non_empty_str(value, field_name)
    if not color.startswith("#") or len(color) not in (4, 7):
        raise ValueError(f"'{field_name}' must be a valid hex color like '#FDB813', got {color!r}.")
    hex_digits = color[1:]
    if any(ch not in "0123456789abcdefABCDEF" for ch in hex_digits):
        raise ValueError(f"'{field_name}' contains invalid hex characters: {color!r}.")
    return color.upper()


@dataclass
class CelestialBody:
    """Base representation of a celestial body in a star system.

    Parameters
    ----------
    name : str
        Non-empty name of the body.
    mass : float
        Finite mass strictly greater than ``0``.
    color : str, optional
        Hexadecimal color code used for visualization (default is ``"#FFFFFF"``).

    Raises
    ------
    TypeError
        If ``name`` is not a string or ``mass``/``color`` has an invalid type.
    ValueError
        If ``name`` is empty, ``mass <= 0`` or non-finite, or ``color`` is invalid.

    Examples
    --------
    >>> body = CelestialBody(name="Aether-1", mass=1.5, color="#AABBCC")
    >>> body.name
    'Aether-1'
    """

    name: str
    mass: float
    color: str = "#FFFFFF"

    def __post_init__(self) -> None:
        self.name = _validate_non_empty_str(self.name, "name")
        self.mass = _validate_positive_float(self.mass, "mass")
        self.color = _validate_hex_color(self.color, "color")


@dataclass
class Star(CelestialBody):
    """Central star of a star system.

    Parameters
    ----------
    name : str
        Non-empty name of the star.
    mass_solar : float
        Star mass in solar masses (must be ``> 0``).
    radius_visual : float, optional
        Visual radius scale factor for plotting (must be ``> 0``, default ``0.15``).
    color : str, optional
        Hexadecimal color code (default is ``"#FDB813"``).

    Examples
    --------
    >>> star = Star(name="Solarius-V", mass_solar=1.15, radius_visual=0.18)
    >>> star.mass_solar
    1.15
    """

    mass_solar: float = field(init=False)
    radius_visual: float = 0.15
    color: str = "#FDB813"

    def __init__(
        self,
        name: str,
        mass_solar: float,
        radius_visual: float = 0.15,
        color: str = "#FDB813",
    ) -> None:
        self.radius_visual = _validate_positive_float(radius_visual, "radius_visual")
        super().__init__(name=name, mass=mass_solar, color=color)
        self.mass_solar = self.mass


@dataclass
class Planet(CelestialBody):
    """Orbiting planet or custom body within a star system.

    Parameters
    ----------
    name : str
        Non-empty name of the body.
    mass_earth : float
        Mass in Earth masses (must be ``> 0``).
    semi_major_axis_au : float
        Semi-major axis in astronomical units (must be ``> 0``).
    eccentricity : float, optional
        Orbital eccentricity in ``[0.0, 1.0)`` (default is ``0.0``).
    inclination_deg : float, optional
        Orbital inclination in degrees (default is ``0.0``).
    phase_rad : float, optional
        Initial mean anomaly / phase in radians (default is ``0.0``).
    kind : str, optional
        Classification label such as ``"rocky_planet"`` or ``"ocean_world"``
        (default is ``"planet"``).
    color : str, optional
        Hexadecimal color code (default is ``"#4EA8DE"``).

    Examples
    --------
    >>> p = Planet(name="Cinder", mass_earth=1.4, semi_major_axis_au=0.72, eccentricity=0.08)
    >>> p.semi_major_axis_au
    0.72
    """

    mass_earth: float = field(init=False)
    semi_major_axis_au: float = 1.0
    eccentricity: float = 0.0
    inclination_deg: float = 0.0
    phase_rad: float = 0.0
    kind: str = "planet"
    color: str = "#4EA8DE"

    def __init__(
        self,
        name: str,
        mass_earth: float,
        semi_major_axis_au: float,
        eccentricity: float = 0.0,
        inclination_deg: float = 0.0,
        phase_rad: float = 0.0,
        kind: str = "planet",
        color: str = "#4EA8DE",
    ) -> None:
        self.semi_major_axis_au = _validate_positive_float(semi_major_axis_au, "semi_major_axis_au")
        ecc = _validate_finite_float(eccentricity, "eccentricity")
        if not (0.0 <= ecc < 1.0):
            raise ValueError(f"'eccentricity' must be in [0.0, 1.0), got {ecc!r}.")
        self.eccentricity = ecc
        self.inclination_deg = _validate_finite_float(inclination_deg, "inclination_deg")
        self.phase_rad = _validate_finite_float(phase_rad, "phase_rad")
        self.kind = _validate_non_empty_str(kind, "kind")
        super().__init__(name=name, mass=mass_earth, color=color)
        self.mass_earth = self.mass


@dataclass
class StarSystem:
    """Container representing a star system with one central star and orbiting bodies.

    Parameters
    ----------
    system_name : str
        Non-empty name of the star system.
    star : Star
        Central star instance.
    bodies : list[Planet]
        Non-empty list of orbiting ``Planet`` instances.
    theme : str, optional
        Narrative or visual theme tag (default is ``"sci-fi"``).

    Examples
    --------
    >>> star = Star("Solarius-V", 1.15)
    >>> planet = Planet("Cinder", 1.4, 0.72, eccentricity=0.08)
    >>> system = StarSystem("Aethelgard Prime", star=star, bodies=[planet])
    >>> len(system.bodies)
    1
    """

    system_name: str
    star: Star
    bodies: list[Planet]
    theme: str = "sci-fi"

    def __post_init__(self) -> None:
        self.system_name = _validate_non_empty_str(self.system_name, "system_name")
        if not isinstance(self.star, Star):
            raise TypeError(f"'star' must be a Star instance, got {type(self.star).__name__}.")
        if not isinstance(self.bodies, list):
            raise TypeError(f"'bodies' must be a list of Planet instances, got {type(self.bodies).__name__}.")
        if len(self.bodies) == 0:
            raise ValueError("'bodies' must contain at least one Planet.")
        for body in self.bodies:
            if not isinstance(body, Planet):
                raise TypeError(f"Each item in 'bodies' must be a Planet, got {type(body).__name__}.")
        self.theme = _validate_non_empty_str(self.theme, "theme")

    def total_planetary_mass_earth(self) -> float:
        """Compute total planetary mass in Earth masses using functional summation.

        Returns
        -------
        float
            Sum of ``mass_earth`` across all bodies in the system.

        Examples
        --------
        >>> star = Star("Solarius-V", 1.15)
        >>> p1 = Planet("Cinder", 1.4, 0.72)
        >>> p2 = Planet("Thalassa", 2.3, 1.45)
        >>> sys_obj = StarSystem("Test", star, [p1, p2])
        >>> round(sys_obj.total_planetary_mass_earth(), 2)
        3.7
        """
        return float(sum(map(lambda p: p.mass_earth, self.bodies)))