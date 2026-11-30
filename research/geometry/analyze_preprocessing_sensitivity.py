"""Measure paired sensitivity to further processing of the published field outlines."""

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.errors import GEOSException
from shapely.geometry import Polygon

from ftw_geometry.core import descriptors
from ftw_geometry.io.manifests import file_digest, write_json

from research.geometry.select_descriptor_pilot import now


KEY = ["window_id", "collection", "id"]
GEOMETRY_MEASURES = descriptors.DESCRIPTOR_COLUMNS[1:]
MEASURES = [*GEOMETRY_MEASURES, "hole_boundary_m"]
FLAGS = {"narrow_neck", "orientation_ambiguous"}
DISCRETE = FLAGS | {"hole_count"}
SCENARIOS = [
    ("baseline", None, None),
    ("simplify_2.5m", 2.5, None),
    ("simplify_5m", 5, None),
    ("simplify_10m", 10, None),
    ("fill_lt20m2", None, 20),
    ("fill_lt100m2", None, 100),
]


def measure(geometry, tolerance, hole_limit):
    try:
        if tolerance is not None:
            geometry = geometry.simplify(tolerance, preserve_topology=True)
        if hole_limit is not None:
            keep = [
                ring for ring in geometry.interiors if Polygon(ring).area >= hole_limit
            ]
            if len(keep) != len(geometry.interiors):
                geometry = Polygon(geometry.exterior, keep)
        return {
            "status": "ok",
            **descriptors.polygon_descriptors(geometry),
            "hole_boundary_m": sum(ring.length for ring in geometry.interiors),
        }
    except (GEOSException, ValueError) as exc:
        return {"status": f"{type(exc).__name__}: {exc}"}


def summarize(frame, scenario, group, kind, feature):
    old = frame[feature + "_baseline"].astype(float)
    new = frame[feature].astype(float)
    paired = np.isfinite(old) & np.isfinite(new)
    old, new = old[paired], new[paired]
    delta = new - old
    if feature == "orientation_deg":
        delta = (delta + 90) % 180 - 90
    result = {
        "scenario": scenario,
        "group_kind": kind,
        "group": group,
        "feature": feature,
        "fields": len(frame),
        "measurement_failures": int(frame.status.ne("ok").sum()),
        "paired_n": len(delta),
        "changed_n": int((~np.isclose(delta, 0, atol=1e-9)).sum()),
        "median_delta": delta.median(),
        "median_abs_delta": delta.abs().median(),
        "p95_abs_delta": delta.abs().quantile(0.95),
    }
    if feature in DISCRETE:
        result.update(
            increased=int((delta > 0).sum()), decreased=int((delta < 0).sum())
        )
    if (
        feature in DISCRETE
        or feature == "orientation_deg"
        or min(old.nunique(), new.nunique()) < 2
    ):
        return result
    old_rank, new_rank = old.rank(pct=True), new.rank(pct=True)
    result.update(
        spearman=old_rank.corr(new_rank),
        median_abs_pct_rank_change=(new_rank - old_rank).abs().median(),
        p95_abs_pct_rank_change=(new_rank - old_rank).abs().quantile(0.95),
        baseline_bottom_n=int((old_rank <= 0.25).sum()),
        retained_bottom_n=int(((old_rank <= 0.25) & (new_rank <= 0.25)).sum()),
        baseline_top_n=int((old_rank > 0.75).sum()),
        retained_top_n=int(((old_rank > 0.75) & (new_rank > 0.75)).sum()),
    )
    return result


def review_examples(examples, scenarios):
    results = []
    for label, frames in scenarios.items():
        columns = sorted(set(examples["first"]) | set(examples["second"]))
        ranks = frames.groupby("zone_id")[columns].rank(pct=True)
        values = frames.set_index(KEY)
        ranks.index = values.index
        for row in examples.itertuples(index=False):
            key = (row.window_id, row.collection, row.id)
            signed_gap = ranks.loc[key, row.first] - ranks.loc[key, row.second]
            results.append(
                {
                    **row._asdict(),
                    "scenario": label,
                    "status": values.loc[key, "status"],
                    "first_remeasured": values.loc[key, row.first],
                    "second_remeasured": values.loc[key, row.second],
                    "signed_rank_gap": signed_gap,
                    "hole_count": values.loc[key, "hole_count"],
                    "hole_boundary_m": values.loc[key, "hole_boundary_m"],
                }
            )
    result = pd.DataFrame(results)
    baseline = result.loc[result.scenario.eq("baseline")]
    np.testing.assert_allclose(
        baseline.first_value, baseline.first_remeasured, atol=1e-9, rtol=1e-9
    )
    np.testing.assert_allclose(
        baseline.second_value, baseline.second_remeasured, atol=1e-9, rtol=1e-9
    )
    np.testing.assert_allclose(
        baseline.absolute_rank_difference, baseline.signed_rank_gap.abs(), atol=1e-9
    )
    columns = [*KEY, "first", "second"]
    result = result.merge(
        baseline[columns + ["signed_rank_gap"]].rename(
            columns={"signed_rank_gap": "baseline_signed_rank_gap"}
        ),
        on=columns,
        validate="many_to_one",
    )
    return result


def run(source, review, output):
    source, review, output = (
        Path(p).expanduser().resolve() for p in (source, review, output)
    )
    if any(output == root or root in output.parents for root in (source, review)):
        raise ValueError("Use an output directory outside the frozen inputs")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a fresh output directory")

    manifest = json.loads((source / "complete.json").read_text())
    review_manifest = json.loads((review / "complete.json").read_text())
    primary_name = "primary-descriptors.parquet"
    if manifest["schema_version"] != descriptors.DESCRIPTOR_VERSION:
        raise ValueError("Frozen descriptors use a different schema")
    if (
        manifest["output_sha256"][primary_name]
        != review_manifest["primary_input_sha256"]
    ):
        raise ValueError("The disagreement review belongs to a different population")

    inputs = {
        source / "complete.json": file_digest(source / "complete.json"),
        review / "complete.json": file_digest(review / "complete.json"),
    }

    def verify(root, name, expected):
        path = root / name
        actual = file_digest(path)
        if actual != expected:
            raise ValueError(f"Changed input: {path}")
        inputs[path] = actual
        return path

    examples_name = "examples-with-links.csv"
    examples = pd.read_csv(
        verify(review, examples_name, review_manifest["output_sha256"][examples_name])
    )
    frozen = pd.read_parquet(
        verify(source, primary_name, manifest["output_sha256"][primary_name])
    )
    if (
        frozen.duplicated(["collection", "id"]).any()
        or not frozen.sample_role.eq("primary").all()
    ):
        raise ValueError("Expected unique primary field identities")

    windows = []
    measured = {label: [] for label, _, _ in SCENARIOS}
    for entry in manifest["windows"]:
        window_id = entry["window_id"]
        name = f"{window_id}/descriptors.parquet"
        fields = gpd.read_parquet(verify(source, name, manifest["output_sha256"][name]))
        if (
            len(fields) != entry["assigned_fields"]
            or not fields.sample_role.eq(entry["role"]).all()
        ):
            raise ValueError(f"Window population mismatch: {window_id}")
        windows.append(
            {key: entry[key] for key in ("window_id", "role", "assigned_fields")}
        )
        if fields.empty:
            continue
        metric_crs = fields.measurement_crs.unique().item()
        projected = fields.to_crs(metric_crs)
        identity = fields[KEY + ["zone_id", "sample_role"]].reset_index(drop=True)
        for label, tolerance, hole_limit in SCENARIOS:
            measurements = pd.DataFrame.from_records(
                (
                    measure(geometry, tolerance, hole_limit)
                    for geometry in projected.geometry
                ),
                columns=["status", *MEASURES],
            )
            measured[label].append(pd.concat([identity, measurements], axis=1))
        print(f"{window_id}: {len(fields):,} fields measured", flush=True)

    frames = {
        label: pd.concat(tables, ignore_index=True)
        for label, tables in measured.items()
    }
    baseline = frames["baseline"]
    primary = baseline.loc[baseline.sample_role.eq("primary")].merge(
        frozen[KEY + GEOMETRY_MEASURES],
        on=KEY,
        how="outer",
        indicator=True,
        validate="one_to_one",
        suffixes=("", "_saved"),
    )
    if not primary._merge.eq("both").all() or not baseline.status.eq("ok").all():
        raise ValueError("Baseline geometry and frozen identities did not reproduce")
    for feature in GEOMETRY_MEASURES:
        if feature in DISCRETE:
            np.testing.assert_array_equal(primary[feature], primary[feature + "_saved"])
        else:
            np.testing.assert_allclose(
                primary[feature],
                primary[feature + "_saved"],
                rtol=1e-9,
                atol=1e-9,
                err_msg=feature,
            )

    baselines = baseline[KEY + MEASURES].rename(
        columns={key: key + "_baseline" for key in MEASURES}
    )
    for label, frame in frames.items():
        coupled = frame.merge(baselines, on=KEY, validate="one_to_one")
        coupled["size_band"] = pd.cut(
            coupled.area_m2_baseline,
            [0, 1000, 10000, 100000, np.inf],
            right=False,
            labels=["under_0.1ha", "0.1_to_1ha", "1_to_10ha", "10ha_plus"],
        )
        frames[label] = coupled

    results = []
    for label, frame in frames.items():
        if label == "baseline":
            continue
        primary = frame.loc[frame.sample_role.eq("primary")]
        groups = {("pooled", "all"): primary}
        groups.update(
            {
                ("size_band", b): group
                for b, group in primary.groupby("size_band", observed=True)
            }
        )
        for entry in windows:
            name = entry["window_id"]
            window = frame.loc[frame.window_id.eq(name)]
            groups[("window" if entry["role"] == "primary" else "diagnostic", name)] = (
                window
            )
            if entry["role"] == "primary":
                groups.update(
                    {
                        ("window_size_band", f"{name}|{b}"): group
                        for b, group in window.groupby("size_band", observed=True)
                    }
                )
        results.extend(
            summarize(group, label, name, kind, feature)
            for (kind, name), group in groups.items()
            for feature in MEASURES
        )

    review_results = review_examples(
        examples,
        {label: f.loc[f.sample_role.eq("primary")] for label, f in frames.items()},
    )
    output.mkdir(parents=True, exist_ok=True)
    for label, frame in frames.items():
        frame.to_parquet(output / f"{label}.parquet", index=False)
    pd.DataFrame(results).to_csv(output / "summary.csv", index=False)
    pd.DataFrame(windows).to_csv(output / "windows.csv", index=False)
    review_results.to_csv(output / "disagreement-examples.csv", index=False)
    write_json(
        output / "complete.json",
        {
            "completed_at": now(),
            "descriptor_schema": descriptors.DESCRIPTOR_VERSION,
            "shapely": shapely.__version__,
            "geos": shapely.geos_version_string,
            "scenarios": [
                {
                    "name": name,
                    "simplification_m": tolerance,
                    "fill_holes_strictly_below_m2": hole_limit,
                }
                for name, tolerance, hole_limit in SCENARIOS
            ],
            "input_sha256": {str(path): digest for path, digest in inputs.items()},
            "source_sha256": {
                p.name: file_digest(p)
                for p in (Path(__file__), Path(descriptors.__file__))
            },
            "output_sha256": {p.name: file_digest(p) for p in sorted(output.iterdir())},
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen_descriptors")
    parser.add_argument("disagreement_review")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    run(args.frozen_descriptors, args.disagreement_review, args.out_dir)
