# Technical Specification: Custom Star System Engine

## 1. Overview
`custom_star_engine` is a lightweight Python package for generating, validating, simulating, and visualizing fictional or randomly generated star systems from JSON configurations. It renders interactive 3D infographics and analytical summaries of custom planetary systems (such as sci-fi or procedural worlds).

## 2. Input JSON Schema
A JSON configuration defines a fictional or procedurally generated star system:

```json
{
  "system_name": "Aethelgard Prime",
  "theme": "sci-fi",
  "star": {
    "name": "Solarius-V",
    "mass_solar": 1.15,
    "radius_visual": 0.18,
    "color": "#FDB813"
  },
  "bodies": [
    {
      "name": "Cinder",
      "kind": "rocky_planet",
      "mass_earth": 1.4,
      "semi_major_axis_au": 0.72,
      "eccentricity": 0.08,
      "inclination_deg": 2.5,
      "phase_rad": 0.5,
      "color": "#D96B27"
    },
    {
      "name": "thalassa",
      "kind": "ocean_world",
      "mass_earth": 2.3,
      "semi_major_axis_au": 1.45,
      "eccentricity": 0.03,
      "inclination_deg": -1.2,
      "phase_rad": 2.1,
      "color": "#2A9D8F"
    }
  ]
}