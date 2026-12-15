"""JSON configuration loader and schema validator for custom star systems."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from custom_star_engine.src.decorators import log_call
from custom_star_engine.src.models import Planet, Star, StarSystem


def _require_dict(data: Any, context: str) -> dict[str, Any]:
    """Ensure data is a JSON object (dict) and return it."""
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object for '{context}', got {type(data).__name__}.")
    return data


def _require_key(mapping: dict[str, Any], key: str, context: str) -> Any:
    """Ensure key is present in mapping and return its value."""
    if key not in mapping:
        raise ValueError(f"Missing required field '{key}' in '{context}'.")
    return mapping[key]


def _parse_star(raw_star: Any) -> Star:
    """Parse and validate a star dictionary into a Star instance."""
    star_dict = _require_dict(raw_star, "star")
    name = _require_key(star_dict, "name", "star")
    mass_solar = _require_key(star_dict, "mass_solar", "star")
    radius_visual = star_dict.get("radius_visual", 0.15)
    color = star_dict.get("color", "#FDB813")
    return Star(
        name=name,
        mass_solar=mass_solar,
        radius_visual=radius_visual,
        color=color,
    )


def _parse_planet(raw_body: Any, index: int) -> Planet:
    """Parse and validate a planet entry dictionary into a Planet instance."""
    ctx = f"bodies[{index}]"
    body_dict = _require_dict(raw_body, ctx)
    name = _require_key(body_dict, "name", ctx)
    mass_earth = _require_key(body_dict, "mass_earth", ctx)
    semi_major_axis_au = _require_key(body_dict, "semi_major_axis_au", ctx)
    eccentricity = body_dict.get("eccentricity", 0.0)
    inclination_deg = body_dict.get("inclination_deg", 0.0)
    phase_rad = body_dict.get("phase_rad", 0.0)
    kind = body_dict.get("kind", "planet")
    color = body_dict.get("color", "#4EA8DE")
    return Planet(
        name=name,
        mass_earth=mass_earth,
        semi_major_axis_au=semi_major_axis_au,
        eccentricity=eccentricity,
        inclination_deg=inclination_deg,
        phase_rad=phase_rad,
        kind=kind,
        color=color,
    )


def build_system_from_dict(payload: dict[str, Any]) -> StarSystem:
    """Build a validated ``StarSystem`` instance from a parsed JSON dictionary.

    Parameters
    ----------
    payload : dict[str, Any]
        Dictionary matching the star system configuration schema with
        ``"system_name"``, ``"star"``, ``"bodies"``, and optional ``"theme"``.

    Returns
    -------
    StarSystem
        Constructed and validated star system model.

    Raises
    ------
    TypeError
        If ``payload`` is not a ``dict`` or field types are invalid.
    ValueError
        If required keys are missing or numeric/string constraints fail.

    Examples
    --------
    >>> cfg = {
    ...     "system_name": "Solarius System",
    ...     "theme": "sci-fi",
    ...     "star": {"name": "Solarius-V", "mass_solar": 1.15, "radius_visual": 0.18, "color": "#FDB813"},
    ...     "bodies": [{"name": "Cinder", "kind": "rocky_planet", "mass_earth": 1.4, "semi_major_axis_au": 0.72}],
    ... }
    >>> sys_obj = build_system_from_dict(cfg)
    >>> sys_obj.star.name
    'Solarius-V'
    """
    if not isinstance(payload, dict):
        raise TypeError(f"'payload' must be a dict, got {type(payload).__name__}.")

    system_name = _require_key(payload, "system_name", "root")
    star = _parse_star(_require_key(payload, "star", "root"))
    raw_bodies = _require_key(payload, "bodies", "root")
    if not isinstance(raw_bodies, list):
        raise ValueError(f"'bodies' must be a list, got {type(raw_bodies).__name__}.")

    planets = [_parse_planet(item, idx) for idx, item in enumerate(raw_bodies)]
    theme = payload.get("theme", "sci-fi")
    return StarSystem(system_name=system_name, star=star, bodies=planets, theme=theme)


@log_call()
def load_star_system(json_path: str | Path) -> StarSystem:
    """Load and validate a ``StarSystem`` from a JSON configuration file.

    Parameters
    ----------
    json_path : str | Path
        Path to the UTF-8 encoded JSON configuration file.

    Returns
    -------
    StarSystem
        Validated star system loaded from disk.

    Raises
    ------
    TypeError
        If ``json_path`` is not a ``str`` or ``Path``.
    FileNotFoundError
        If the target file does not exist.
    ValueError
        If the file contains malformed JSON or violates schema constraints.

    Examples
    --------
    >>> import json, tempfile
    >>> cfg = {
    ...     "system_name": "Demo",
    ...     "star": {"name": "Sun-X", "mass_solar": 1.0},
    ...     "bodies": [{"name": "World-1", "mass_earth": 1.0, "semi_major_axis_au": 1.0}],
    ... }
    >>> with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tmp:
    ...     _ = json.dump(cfg, tmp)
    ...     path = tmp.name
    >>> loaded = load_star_system(path)
    >>> loaded.system_name
    'Demo'
    """
    if not isinstance(json_path, (str, Path)):
        raise TypeError(f"'json_path' must be a str or Path, got {type(json_path).__name__}.")

    path = Path(json_path)
    if not path.is_file():
        raise FileNotFoundError(f"Star system configuration file not found: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in '{path}': {exc}") from exc

    return build_system_from_dict(parsed)