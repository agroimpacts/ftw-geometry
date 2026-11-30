"""Compare fixed 10 km pilot sites with nested 5 km squares."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from ftw_geometry.io.manifests import file_digest, write_json
from research.geometry.select_descriptor_pilot import now


FEATURES = (
    "area_m2",
    "elongation",
    "rectangularity",
    "circularity",
    "convex_hull_index",
    "solidity",
)
MEDIANS = [f"{feature}_median" for feature in FEATURES]
QUADRANTS = ("SW", "SE", "NW", "NE")


def assign_squares(x, y, bounds):
    """Use inclusive center edges and assign shared quadrant edges east/north."""
    xmin, ymin, xmax, ymax = bounds
    if not np.allclose([xmax - xmin, ymax - ymin], 10_000, atol=1e-6, rtol=0):
        raise ValueError("Expected a 10 km square in the original metric CRS")
    if not (
        ((xmin - 1e-6 <= x) & (x <= xmax + 1e-6)).all()
        and ((ymin - 1e-6 <= y) & (y <= ymax + 1e-6)).all()
    ):
        raise ValueError("Frozen field representative point outside its window")
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    center = (abs(x - cx) <= 2_500) & (abs(y - cy) <= 2_500)
    quadrant = np.select(
        [(x < cx) & (y < cy), (x >= cx) & (y < cy), (x < cx) & (y >= cy)],
        QUADRANTS[:3],
        default="NE",
    )
    return center, quadrant


def summarize_squares(fields, bounds, window, zone):
    x, y = fields["point_x"].to_numpy(), fields["point_y"].to_numpy()
    center, quadrant = assign_squares(x, y, bounds)
    assignments = fields[["collection", "id", "point_x", "point_y"]].assign(
        window_id=window, zone_id=zone, center_5km=center, quadrant=quadrant
    )
    squares = {
        "full": fields,
        "center": fields.loc[center],
        **{name: fields.loc[quadrant == name] for name in QUADRANTS},
    }
    rows = []
    for name, subset in squares.items():
        area = 100 if name == "full" else 25
        quantiles = subset[list(FEATURES)].quantile([0.25, 0.5, 0.75])
        rows.append(
            {
                "window_id": window,
                "zone_id": zone,
                "square": name,
                "area_km2": area,
                "field_count": len(subset),
                "fields_per_km2": len(subset) / area,
                **{
                    f"{feature}_{suffix}": quantiles.loc[q, feature]
                    for feature in FEATURES
                    for q, suffix in ((0.25, "q25"), (0.50, "median"), (0.75, "q75"))
                },
            }
        )
    return assignments, rows


def landscape_tables(squares):
    """Equal site weight within each landscape, with a single site omitted at a time."""
    summaries, contrasts = [], []
    metrics = ["fields_per_km2", *MEDIANS]
    for scale in ("full", "center"):
        sites = squares.loc[squares.square.eq(scale)]
        by_zone = {zone: group for zone, group in sites.groupby("zone_id")}
        for zone, group in by_zone.items():
            for metric in metrics:
                values = group.set_index("window_id")[metric]
                summaries.append(
                    {
                        "scale": scale,
                        "zone_id": zone,
                        "metric": metric,
                        "sites_with_value": int(values.count()),
                        "site_median": values.median(),
                        "site_min": values.min(),
                        "site_max": values.max(),
                    }
                )
        for (zone_a, sites_a), (zone_b, sites_b) in combinations(by_zone.items(), 2):
            for metric in metrics:
                a = sites_a.set_index("window_id")[metric]
                b = sites_b.set_index("window_id")[metric]
                for dropped in ["", *a.index, *b.index]:
                    left = a.drop(dropped, errors="ignore").dropna()
                    right = b.drop(dropped, errors="ignore").dropna()
                    gap = (
                        left.median() - right.median()
                        if len(left) and len(right)
                        else np.nan
                    )
                    contrasts.append(
                        {
                            "scale": scale,
                            "zone_a": zone_a,
                            "zone_b": zone_b,
                            "metric": metric,
                            "omitted_window": dropped,
                            "sites_a": len(left),
                            "sites_b": len(right),
                            "difference_a_minus_b": gap,
                        }
                    )
    return pd.DataFrame(summaries), pd.DataFrame(contrasts)


def run(descriptors, extracts, output):
    descriptors, extracts, output = (
        Path(p).expanduser().resolve() for p in (descriptors, extracts, output)
    )
    if any(
        output == root or root in output.parents for root in (descriptors, extracts)
    ):
        raise ValueError("Keep outputs outside the frozen inputs")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a fresh output directory")
    manifest_path = descriptors / "complete.json"
    manifest = json.loads(manifest_path.read_text())
    inputs = {str(manifest_path): file_digest(manifest_path)}

    def verified(path, expected=None):
        digest = file_digest(path)
        if expected is not None and digest != expected:
            raise ValueError(f"Changed frozen input: {path}")
        inputs[str(path)] = digest
        return path

    assigned, rows = [], []
    for entry in manifest["windows"]:
        if entry["role"] != "primary":
            continue
        window = entry["window_id"]
        source = extracts / window
        checkpoint = json.loads(verified(source / "complete.json").read_text())
        provenance_path = verified(
            source / "provenance.json", checkpoint["sha256"]["provenance.json"]
        )
        props = json.loads(provenance_path.read_text())["window"]["properties"]
        name = f"{window}/descriptors.parquet"
        fields = gpd.read_parquet(
            verified(descriptors / name, manifest["output_sha256"][name])
        )
        if (
            props["window_id"] != window
            or props["role"] != "primary"
            or len(fields) != entry["assigned_fields"]
            or not fields.window_id.eq(window).all()
            or not fields.zone_id.eq(props["zone_id"]).all()
            or not fields.measurement_crs.eq(props["metric_crs"]).all()
            or not np.isfinite(fields[list(FEATURES)].to_numpy(dtype=float)).all()
        ):
            raise ValueError(f"Frozen population or CRS mismatch: {window}")
        points = fields.to_crs(props["metric_crs"]).representative_point()
        assignment, summaries = summarize_squares(
            fields.assign(point_x=points.x, point_y=points.y),
            props["metric_bounds"],
            window,
            props["zone_id"],
        )
        assigned.append(assignment)
        rows.extend(summaries)

    membership = pd.concat(assigned, ignore_index=True)
    if membership.duplicated(["collection", "id"]).any():
        raise ValueError("Repeated field identity among primary windows")
    squares = pd.DataFrame(rows)
    if not squares.groupby("window_id").size().eq(6).all():
        raise ValueError("Expected six summaries per window")
    summaries, contrasts = landscape_tables(squares)
    output.mkdir(parents=True, exist_ok=True)
    membership.to_parquet(output / "field-membership.parquet", index=False)
    squares.to_csv(output / "square-summaries.csv", index=False)
    summaries.to_csv(output / "landscape-summaries.csv", index=False)
    contrasts.to_csv(output / "leave-one-window-out.csv", index=False)
    write_json(
        output / "complete.json",
        {
            "completed_at": now(),
            "primary_windows": squares.window_id.nunique(),
            "assigned_fields": len(membership),
            "source_sha256": file_digest(Path(__file__)),
            "input_sha256": inputs,
            "output_sha256": {p.name: file_digest(p) for p in sorted(output.iterdir())},
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen_descriptors")
    parser.add_argument("polygon_extracts")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    run(args.frozen_descriptors, args.polygon_extracts, args.out_dir)
