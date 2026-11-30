import numpy as np
import pandas as pd

from research.geometry.analyze_window_scale import (
    FEATURES,
    assign_squares,
    landscape_tables,
    summarize_squares,
)


def test_shared_edges_partition_quadrants_and_center_edges_are_inclusive():
    x = np.array([0, 5_000, 4_999, 5_000, 7_500, 7_501, 10_000])
    y = np.array([0, 4_999, 5_000, 5_000, 2_500, 2_500, 10_000])
    center, quadrant = assign_squares(x, y, (0, 0, 10_000, 10_000))
    assert center.tolist() == [False, True, True, True, True, False, False]
    assert quadrant.tolist() == ["SW", "SE", "NW", "NE", "SE", "SE", "NE"]


def test_empty_square_has_zero_density_and_no_descriptor_median():
    fields = pd.DataFrame(
        {"collection": ["c"], "id": ["p"], "point_x": [500], "point_y": [900]}
    ).assign(**{feature: 123.0 for feature in FEATURES})
    _, rows = summarize_squares(fields, (0, 0, 10_000, 10_000), "site", "zone")
    squares = pd.DataFrame(rows).set_index("square")
    assert squares.at["center", "fields_per_km2"] == 0
    assert np.isnan(squares.at["center", "area_m2_median"])
    assert squares.at["SW", "area_m2_median"] == squares.at["full", "area_m2_median"]
    assert squares.loc[["SW", "SE", "NW", "NE"], "field_count"].sum() == 1


def test_omitting_only_site_with_shape_values_leaves_difference_undefined():
    sites = pd.DataFrame(
        {
            "window_id": ["a1", "a2", "b1", "b2"],
            "zone_id": ["a", "a", "b", "b"],
            "square": ["full"] * 4,
            "fields_per_km2": [0, 100, 5, 10],
            **{f"{f}_median": [np.nan, 25.0, 6.0, 8.0] for f in FEATURES},
        }
    )
    summaries, contrasts = landscape_tables(sites)
    area = contrasts.loc[contrasts.metric.eq("area_m2_median")].set_index(
        "omitted_window"
    )
    assert area.at["", "difference_a_minus_b"] == 18
    assert area.at["a2", "sites_a"] == 0
    assert np.isnan(area.at["a2", "difference_a_minus_b"])
    density = summaries.loc[
        summaries.metric.eq("fields_per_km2") & summaries.zone_id.eq("a")
    ]
    assert density.iloc[0].site_median == 50
