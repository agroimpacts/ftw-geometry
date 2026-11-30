import numpy as np
import pandas as pd
from shapely.geometry import Polygon, box

from research.geometry.analyze_preprocessing_sensitivity import measure, summarize


def test_hole_threshold_is_strict_and_does_not_change_outer_ring():
    shell = box(0, 0, 40, 20).exterior
    small = box(2, 2, 5, 5).exterior
    at_threshold = box(10, 2, 14, 7).exterior
    geometry = Polygon(shell, [small, at_threshold])
    original = measure(geometry, None, None)
    filled = measure(geometry, None, 20)

    assert original["hole_count"] == 2
    assert filled["hole_count"] == 1
    assert filled["hole_area_m2"] == 20
    assert filled["area_m2"] - original["area_m2"] == 9
    assert original["perimeter_m"] - filled["perimeter_m"] == 12
    assert filled["perimeter_m"] - filled["hole_boundary_m"] == shell.length
    assert filled["rectangle_area_m2"] == original["rectangle_area_m2"]
    assert len(geometry.interiors) == 2


def test_axial_orientation_change_and_failed_geometry_counted():
    frame = pd.DataFrame(
        {
            "status": ["ok", "ok", measure(Polygon(), None, None)["status"]],
            "orientation_deg_baseline": [179.0, 40.0, 30.0],
            "orientation_deg": [1.0, np.nan, np.nan],
        }
    )
    row = summarize(frame, "simplify_5m", "example", "window", "orientation_deg")
    assert row["fields"] == 3
    assert row["measurement_failures"] == 1
    assert row["paired_n"] == 1
    assert row["median_delta"] == 2
    assert "spearman" not in row


def test_extreme_retention_uses_the_same_valid_fields_and_keeps_ties():
    frame = pd.DataFrame(
        {
            "status": ["ok"] * 4 + ["ValueError: missing"],
            "circularity_baseline": [0.1, 0.1, 0.6, 0.9, 0.99],
            "circularity": [0.1, 0.1, 0.9, 0.6, np.nan],
        }
    )
    row = summarize(frame, "simplify_5m", "example", "window", "circularity")
    assert row["paired_n"] == 4
    assert row["baseline_bottom_n"] == row["retained_bottom_n"] == 0
    assert row["baseline_top_n"] == 1
    assert row["retained_top_n"] == 0
