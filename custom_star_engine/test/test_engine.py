"""Unit tests for custom_star_engine."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from custom_star_engine import (
    Planet,
    Star,
    StarSystem,
    build_system_from_dict,
    compute_orbit_points,
    compute_system_orbits,
    load_star_system,
    orbital_period_years,
    plot_star_system_3d,
)


class TestStarEngine(unittest.TestCase):
    """Test suite covering models, mechanics, JSON I/O, and 3D plotting."""

    def setUp(self) -> None:
        self.star = Star(name="Solarius-V", mass_solar=1.15, radius_visual=0.18, color="#FDB813")
        self.cinder = Planet(
            name="Cinder",
            mass_earth=1.4,
            semi_major_axis_au=0.72,
            eccentricity=0.08,
            inclination_deg=2.5,
            phase_rad=0.4,
            kind="rocky_planet",
            color="#D95D39",
        )
        self.system = StarSystem(
            system_name="Solarius System",
            star=self.star,
            bodies=[self.cinder],
            theme="sci-fi",
        )

    def test_models_validation(self) -> None:
        with self.assertRaises(ValueError):
            Star(name="", mass_solar=1.0)
        with self.assertRaises(ValueError):
            Planet(name="BadEcc", mass_earth=1.0, semi_major_axis_au=1.0, eccentricity=1.0)
        with self.assertRaises(ValueError):
            StarSystem(system_name="Empty", star=self.star, bodies=[])
        with self.assertRaises(TypeError):
            StarSystem(system_name="BadStar", star="not_a_star", bodies=[self.cinder])  # type: ignore[arg-type]

    def test_orbital_period_and_points(self) -> None:
        period = orbital_period_years(4.0, star_mass_solar=1.0)
        self.assertAlmostEqual(period, 8.0, places=5)
        with self.assertRaises(ValueError):
            orbital_period_years(-1.0, star_mass_solar=1.0)

        x, y, z = compute_orbit_points(self.cinder, num_points=64)
        self.assertEqual(x.shape, (64,))
        self.assertTrue(np.all(np.isfinite(x)))
        self.assertTrue(np.all(np.isfinite(y)))
        self.assertTrue(np.all(np.isfinite(z)))

        orbits = compute_system_orbits(self.system, num_points=32)
        self.assertIn("Cinder", orbits)

    def test_json_loader_and_visualizer(self) -> None:
        sample = {
            "system_name": "Solarius System",
            "theme": "sci-fi",
            "star": {"name": "Solarius-V", "mass_solar": 1.15, "radius_visual": 0.18, "color": "#FDB813"},
            "bodies": [{"name": "Cinder", "kind": "rocky_planet", "mass_earth": 1.4, "semi_major_axis_au": 0.72}],
        }
        built = build_system_from_dict(sample)
        self.assertEqual(built.system_name, "Solarius System")

        tmp_path = Path("custom_star_engine/test/_tmp_system.json")
        try:
            tmp_path.write_text(json.dumps(sample), encoding="utf-8")
            loaded = load_star_system(tmp_path)
            self.assertEqual(loaded.star.name, "Solarius-V")
        finally:
            if tmp_path.exists():
                tmp_path.unlink()

        with self.assertRaises(FileNotFoundError):
            load_star_system("custom_star_engine/test/does_not_exist.json")

        fig, _ax = plot_star_system_3d(self.system, num_points=24, show_labels=False)
        plt.close(fig)


if __name__ == "__main__":
    unittest.main()