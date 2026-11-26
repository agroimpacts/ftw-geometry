"""Common-descriptor comparison of approved Lubushi and frozen Bahia diagnostics."""

import argparse
import copy
import html
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from ftw_geometry.core import analysis, descriptors
from ftw_geometry.core.analysis import summarize_regions
from ftw_geometry.core.descriptors import (
    DESCRIPTOR_COLUMNS,
    DESCRIPTOR_VERSION,
    describe_polygons,
)
from ftw_geometry.io.manifests import file_digest, write_json
from ftw_geometry.io.sources import now
from shapely.geometry import Polygon, shape

from research.geometry import describe_descriptor_pilot, summarize_descriptor_pilot
from research.geometry.describe_descriptor_pilot import (
    common_scales,
    descriptor_map,
    single_polygon,
)
from research.geometry.summarize_descriptor_pilot import (
    GAP_RADII,
    enrich_summary,
    measured_context,
    plot_profiles,
    verify,
    write_context_dataset,
)

BAHIA_ID = "bahia_45_871_pivots_w35km"
ZAMBIA_COLLECTION = "mapping-africa-zambia-2024-v4"


def normalize_zambia(raw):
    """Namespace source attributes so common descriptors cannot overwrite them."""
    names = {
        c: c if c.startswith("source_") else "source_" + c
        for c in raw.columns
        if c != raw.geometry.name
    }
    if len(set(names.values())) != len(names):
        raise ValueError("Source attribute namespace collision")
    fields = raw.rename(columns=names).copy()
    fields["collection"] = ZAMBIA_COLLECTION
    fields["id"] = fields.source_field_row_id.astype("int64").astype(str)
    if fields.id.isna().any() or not fields.id.is_unique:
        raise ValueError("Expected unique Zambia field_row_id")
    fields.geometry = fields.geometry.map(single_polygon)
    if not fields.is_valid.all():
        raise ValueError("Invalid source geometry; no implicit repair")
    return fields


def measure_zambia(raw, window, audit):
    fields = normalize_zambia(raw)
    props = window["properties"]
    boundary = (
        gpd.GeoSeries([shape(window["geometry"])], crs=4326)
        .to_crs(props["metric_crs"])
        .iloc[0]
    )
    projected = fields.to_crs(props["metric_crs"])
    assigned = np.array(
        [boundary.covers(g.representative_point()) for g in projected.geometry]
    )
    if not np.array_equal(
        raw.field_row_id.to_numpy(), audit.field_row_id.to_numpy()
    ) or not np.array_equal(assigned, audit.assigned_to_window.to_numpy()):
        raise ValueError("Approved extraction audit/assignment differs")
    selected = fields.loc[assigned].copy()
    measured = selected.merge(
        describe_polygons(selected, props["metric_crs"]), on="id", validate="one_to_one"
    )
    measured["descriptor_version"] = DESCRIPTOR_VERSION
    return fields, measured


def summarize_window(fields, measured, window, destination):
    props = window["properties"]
    crs = props["metric_crs"]
    boundary = gpd.GeoSeries([shape(window["geometry"])], crs=4326).to_crs(crs).iloc[0]
    destination.mkdir()
    table = measured_context(fields, measured, crs)
    write_context_dataset(table, crs, destination / "context-dataset")
    gpd.GeoDataFrame(
        {"window_id": [props["window_id"]]}, geometry=[boundary], crs=crs
    ).to_file(destination / "window.gpkg", driver="GPKG")
    summary = (
        summarize_regions(
            destination / "context-dataset",
            destination / "window.gpkg",
            destination / "regional",
            region_id="window_id",
            edge_policy="include",
            gap_radius_m=max(GAP_RADII),
        )
        .iloc[0]
        .to_dict()
    )
    summary.update(
        zone_id=props["zone_id"],
        metric_crs=crs,
        dataset=props["dataset"],
        sample_role="illustration",
    )
    assigned_path = (
        destination / "regional" / "assigned_fields" / "region-000000.parquet"
    )
    assigned = (
        pd.read_parquet(assigned_path)
        if assigned_path.exists()
        else table.iloc[:0].copy()
    )
    if not len(assigned):
        assigned["nearest_positive_gap_m"] = pd.Series(dtype=float)
    if set(assigned.field_key) != {
        json.dumps([str(c), str(i)]) for c, i in zip(measured.collection, measured.id)
    }:
        raise ValueError("Regional population differs from assigned descriptors")
    summary, assigned, gaps = enrich_summary(summary, assigned, boundary)
    assigned.to_parquet(destination / "assigned-fields.parquet", index=False)
    measured.to_parquet(destination / "descriptors.parquet")
    measured.drop(columns="geometry").to_csv(
        destination / "descriptors.csv", index=False
    )
    write_json(
        destination / "window.geojson",
        {"type": "FeatureCollection", "features": [window]},
    )
    return summary, gaps


def comparison_plots(frames, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Match the regional profile palette (alphabetical zones: Bahia, Lubushi).
    colors = ("tab:orange", "tab:blue")
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    for (label, frame), color in zip(frames.items(), colors):
        axes[0].scatter(
            frame.area_m2 / 1e4,
            frame.circularity,
            s=14,
            alpha=0.4,
            color=color,
            label=f"{label} (n={len(frame):,})",
        )
        for ax, feature, scale in (
            (axes[1], "area_m2", 1e-4),
            (axes[2], "circularity", 1),
        ):
            values = np.sort(frame[feature].to_numpy() * scale)
            ax.step(
                values,
                np.arange(1, len(values) + 1) / len(values),
                where="post",
                color=color,
                label=label,
            )
    axes[0].set_xscale("log")
    axes[0].set(xlabel="Field area (ha, log scale)", ylabel="Circularity", ylim=(0, 1))
    axes[1].set_xscale("log")
    axes[1].set(
        xlabel="Field area (ha, log scale)", ylabel="Fraction of mapped fields ≤ value"
    )
    axes[2].set(
        xlabel="Circularity", xlim=(0, 1), ylabel="Fraction of mapped fields ≤ value"
    )
    for ax in axes:
        ax.grid(alpha=0.2)
        ax.legend()
    fig.suptitle(
        "Lubushi and Bahia: deliberately selected windows, different mapping products"
    )
    fig.tight_layout()
    fig.savefig(out / "size-circularity.png", dpi=170)
    plt.close(fig)


def boundary_components(frame, label):
    """Explain existing circularity without altering geometry or its definition."""
    projected = frame.to_crs(frame.measurement_crs.iloc[0])
    rows = []
    for field in projected.itertuples():
        geometry = field.geometry
        hull = geometry.convex_hull
        inner_length = sum(ring.length for ring in geometry.interiors)
        hole_area = sum(Polygon(ring).area for ring in geometry.interiors)
        hull_circularity = 4 * np.pi * hull.area / hull.length**2
        reconstructed = hull_circularity * field.solidity * field.convex_hull_index**2
        if not np.isclose(reconstructed, field.circularity, rtol=1e-8, atol=1e-10):
            raise ValueError(
                "Circularity decomposition differs from frozen descriptors"
            )
        rows.append(
            {
                "landscape": label,
                "window_id": field.window_id,
                "collection": field.collection,
                "id": field.id,
                "area_m2": field.area_m2,
                "circularity": field.circularity,
                "solidity": field.solidity,
                "convex_hull_index": field.convex_hull_index,
                "hull_circularity": hull_circularity,
                "reconstructed_circularity": reconstructed,
                "exterior_perimeter_m": geometry.exterior.length,
                "interior_perimeter_m": inner_length,
                "interior_perimeter_fraction": inner_length / geometry.length,
                "hole_count": len(geometry.interiors),
                "hole_area_fraction": field.hole_area_fraction,
                "outer_ring_circularity_diagnostic": 4
                * np.pi
                * (geometry.area + hole_area)
                / geometry.exterior.length**2,
            }
        )
    return pd.DataFrame(rows)


def plot_boundary_examples(frame, components, out):
    """Eight largest Bahia polygons; no shape-based example selection or filtering."""
    import matplotlib.pyplot as plt
    from shapely.affinity import translate
    from shapely.plotting import plot_polygon

    examples = frame.nlargest(8, "area_m2").to_crs(frame.measurement_crs.iloc[0])
    details = components.set_index("id")
    fig, axes = plt.subplots(2, 4, figsize=(16, 11))
    for ax, field in zip(axes.flat, examples.itertuples()):
        geometry = translate(
            field.geometry,
            xoff=-field.geometry.centroid.x,
            yoff=-field.geometry.centroid.y,
        )
        plot_polygon(
            geometry,
            ax=ax,
            add_points=False,
            facecolor="#b8dcf0",
            edgecolor="#222",
            linewidth=0.6,
        )
        ax.plot(
            *geometry.convex_hull.exterior.xy, color="tab:orange", linestyle="--", lw=1
        )
        row = details.loc[field.id]
        ax.set_title(
            f"{field.id}\n{field.area_m2 / 1e4:.1f} ha; circularity {field.circularity:.3f}\nInternal boundaries: {row.interior_perimeter_fraction:.1%} of perimeter",
            fontsize=9,
        )
        ax.set_aspect("equal")
        ax.set_xlabel("Relative easting (m)")
        ax.set_ylabel("Relative northing (m)")
    for ax in axes.flat[len(examples) :]:
        ax.set_visible(False)
    fig.suptitle(
        "Eight largest Bahia polygons: original boundaries (black), convex hulls (orange)\nIllustrative examples only; all 69 fields remain in the regional statistics"
    )
    fig.subplots_adjust(
        left=0.06, right=0.98, bottom=0.07, top=0.86, wspace=0.35, hspace=0.7
    )
    fig.savefig(out / "bahia-boundary-examples.png", dpi=170)
    plt.close(fig)


def run(zambia_review, pilot, out, *, approved=False):
    if not approved:
        raise ValueError("User approval of the exact Zambia window is required")
    zambia_review, pilot, out = [
        Path(p).expanduser().resolve() for p in (zambia_review, pilot, out)
    ]
    for root in (zambia_review, pilot):
        if out == root or root in out.parents or out in root.parents:
            raise ValueError("Keep comparison output separate from frozen inputs")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Use a fresh output directory")
    zmanifest = verify(zambia_review, "output_sha256")
    zprovenance = json.loads((zambia_review / "provenance.json").read_text())
    window = copy.deepcopy(zprovenance["window"])
    window["properties"]["approval_status"] = "user approved exact review window"
    window["properties"]["sample_role"] = "illustration"
    descriptor_root = pilot / "descriptor-review-2024"
    verify(descriptor_root, "output_sha256")
    bahia_source = pilot / "polygon-review-2024" / BAHIA_ID
    verify(bahia_source, "sha256")
    bahia_window = json.loads((bahia_source / "provenance.json").read_text())["window"]
    if bahia_window["properties"]["role"] != "diagnostic":
        raise ValueError("Expected the separate Bahia pivot diagnostic")
    bahia_window["properties"].update(
        dataset="FTW 2nd Edition", sample_role="illustration"
    )
    paths = [
        zambia_review / "complete.json",
        zambia_review / "fields.parquet",
        zambia_review / "audit.csv",
        zambia_review / "provenance.json",
        descriptor_root / "complete.json",
        descriptor_root / BAHIA_ID / "descriptors.parquet",
        bahia_source / "complete.json",
        bahia_source / "fields.parquet",
        bahia_source / "provenance.json",
    ]
    hashes = {str(p): file_digest(p) for p in paths}
    raw = gpd.read_parquet(zambia_review / "fields.parquet")
    audit = pd.read_csv(zambia_review / "audit.csv")
    zfields, zmeasured = measure_zambia(raw, window, audit)
    if len(zmeasured) != zprovenance["assigned_fields"]:
        raise ValueError("Approved field count changed")
    bfields = gpd.read_parquet(bahia_source / "fields.parquet")
    bmeasured = gpd.read_parquet(descriptor_root / BAHIA_ID / "descriptors.parquet")
    out.mkdir(parents=True)
    write_json(
        out / "approval.json",
        {
            "recorded_at": now(),
            "user_confirmation": "Yes, that's right",
            "approved_window_sha256": file_digest(
                zambia_review / "proposed-window.geojson"
            ),
            "review_manifest_sha256": file_digest(zambia_review / "complete.json"),
            "frozen_review_stage": zmanifest["stage"],
            "scope": "Exact reviewed Lubushi window and existing Bahia diagnostic; separate illustration",
        },
    )
    entries = [
        ("Lubushi", zfields, zmeasured, window),
        ("Bahia pivots", bfields, bmeasured, bahia_window),
    ]
    combined = pd.concat(
        [f[DESCRIPTOR_COLUMNS] for f in (zmeasured, bmeasured)], ignore_index=True
    )
    scales = common_scales(combined)
    write_json(
        out / "common-color-scales.json",
        {"population": "both illustrative windows only", "scales": scales},
    )
    summaries, gaps, distributions, frames, links = [], [], [], {}, []
    for label, fields, measured, feature in entries:
        props = feature["properties"]
        measured = measured.copy()
        measured["window_id"] = props["window_id"]
        measured["zone_id"] = props["zone_id"]
        measured["sample_role"] = "illustration"
        measured["measurement_crs"] = props["metric_crs"]
        destination = out / props["window_id"]
        summary, gap = summarize_window(fields, measured, feature, destination)
        summaries.append(summary)
        gaps.extend(gap)
        distributions.append(
            pd.read_csv(destination / "regional" / "distributions.csv")
        )
        (destination / "review.html").write_text(
            descriptor_map(
                feature,
                measured,
                scales,
                scale_population="Lubushi and Bahia illustrative fields only",
            )
        )
        frames[label] = measured
        links.append(
            f'<li><a href="{html.escape(props["window_id"])}/review.html">{html.escape(label)}</a>: {len(measured):,} assigned fields</li>'
        )
        print(
            f"{label}: {len(measured):,} assigned fields; median {measured.area_m2.median() / 1e4:.3f} ha; circularity {measured.circularity.median():.3f}",
            flush=True,
        )
    regions = pd.DataFrame(summaries)
    regions.to_csv(out / "regions.csv", index=False)
    regions.to_parquet(out / "regions.parquet", index=False)
    pd.DataFrame(gaps).to_csv(out / "gap-sensitivity.csv", index=False)
    pd.concat(distributions, ignore_index=True).to_csv(
        out / "distributions.csv", index=False
    )
    plot_profiles(regions, out, population_label="Illustrative", figure_height=6.5)
    comparison_plots(frames, out)
    components = pd.concat(
        [boundary_components(frame, label) for label, frame in frames.items()],
        ignore_index=True,
    )
    components.to_csv(out / "boundary-components.csv", index=False)
    plot_boundary_examples(
        frames["Bahia pivots"],
        components.loc[components.landscape.eq("Bahia pivots")],
        out,
    )
    (out / "README.md").write_text(
        "# Lubushi–Bahia landscape illustration\n\n"
        "The user approved the exact Lubushi review window. approval.json records its source hash.\n"
        "Lubushi uses Mapping Africa Zambia 2024 v4; Bahia uses the separate FTW 2024 pivot diagnostic.\n"
        "These are two selected examples, not a representative sample or a model comparison. No primary FTW results were changed.\n\n"
        "Zambia source attributes are namespaced with source_; common schema-3 descriptors are recomputed.\n"
        "Bahia descriptors are reused from frozen outputs. No boundary edits, repairs, size/water filtering or reference scoring occurred.\n"
        "Complete fields are assigned by metric representative point; coverage clips all intersecting fields.\n"
        "regions.csv includes all descriptors, quantiles, area-weighted summaries, orientation and regional topology.\n"
        "gap-sensitivity.csv uses 50/100/250 m positive gaps and complete within-window context; no halo was retrieved.\n"
        "Touching/overlapping neighbors are ignored; observed gap statistics are conditional and radius-censored values are not zeros.\n"
        "Generic per-window regional/ outputs contain unguarded extract-only gaps; combined-table names explicitly mark those.\n"
        "Map scales use both illustration populations, separately from primary FTW color scales.\n"
        "size-circularity.png shows joint distributions and field-count empirical cumulative distributions.\n"
        "boundary-components.csv decomposes circularity = hull circularity × solidity × convex_hull_index².\n"
        "Its outer-ring diagnostic is supplementary and never replaces common circularity (which includes holes).\n"
        "bahia-boundary-examples.png shows the eight largest Bahia polygons, selected by area only, without filtering regional statistics.\n"
        "Imagery dates, detection completeness, spatial resolution and extraction methods differ. High circularity does not establish circular geometry.\n"
        "Mapping Africa README specifies Planet NICFI participant terms; retain the source notices before redistributing.\n"
    )
    (out / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Lubushi–Bahia landscape illustration</title><h1>Lubushi–Bahia landscape illustration</h1>'
        "<p>Two deliberately selected 2024 windows from different mapping products. Detected fields only; no inference, repair or accuracy assessment.</p>"
        '<p><a href="README.md">Methods and limits</a> · <a href="regions.csv">All regional descriptors</a> · <a href="gap-sensitivity.csv">Spacing sensitivity</a></p>'
        "<ul>" + "".join(links) + "</ul>"
        '<img src="size-circularity.png" style="max-width:100%"><img src="descriptor-profiles.png" style="max-width:100%"><img src="landscape-profiles.png" style="max-width:100%">'
        '<h2>Interpreting Bahia circularity</h2><p>Circularity includes internal boundaries. See <a href="boundary-components.csv">boundary components</a>. The following examples are the eight largest fields, selected by area only; regional statistics still include all 69 fields.</p><img src="bahia-boundary-examples.png" style="max-width:100%">'
    )
    for path, digest in hashes.items():
        if file_digest(path) != digest:
            raise ValueError(f"Input changed during comparison: {path}")
    snapshot = out / "code"
    snapshot.mkdir()
    for module in (
        Path(__file__),
        Path(describe_descriptor_pilot.__file__),
        Path(summarize_descriptor_pilot.__file__),
        Path(analysis.__file__),
        Path(descriptors.__file__),
    ):
        (snapshot / module.name).write_bytes(module.read_bytes())
    write_json(
        out / "complete.json",
        {
            "completed_at": now(),
            "illustrative_windows": 2,
            "assigned_fields": len(combined),
            "approved": True,
            "input_sha256": hashes,
            "primary_results_changed": False,
            "descriptor_version": DESCRIPTOR_VERSION,
            "output_sha256": {
                str(p.relative_to(out)): file_digest(p)
                for p in sorted(out.rglob("*"))
                if p.is_file()
            },
        },
    )
    return regions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zambia_review")
    parser.add_argument("pilot")
    parser.add_argument("--out_dir", required=True)
    parser.add_argument("--approve_window", action="store_true")
    args = parser.parse_args()
    run(args.zambia_review, args.pilot, args.out_dir, approved=args.approve_window)
