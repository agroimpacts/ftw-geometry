"""Screenshot-guided 8617 preview only; approximate registration, no application."""

import argparse
import hashlib
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
from PIL import Image
from ftw_geometry.core.descriptors import polygon_descriptors
from ftw_geometry.io.manifests import file_digest, write_json
from shapely.geometry import LineString, shape
from shapely.ops import unary_union

from research.geometry import review_triage_repairs as repair
from research.geometry.select_descriptor_pilot import now
from research.geometry.triage_descriptor_pilot import field_key, verify_inputs


def guided_partition(parent, guides):
    """Use three interior regions as terminals, not eroded/regrown boundaries."""
    remainder = parent.difference(unary_union(guides).buffer(30))
    parts = list(remainder.geoms) if hasattr(remainder, "geoms") else [remainder]
    cores = sorted(parts, key=lambda p: p.area, reverse=True)[:3]
    if len(cores) != 3:
        raise ValueError("Guides do not define three substantial interior regions")
    cores.sort(key=lambda p: -p.centroid.y)
    series = gpd.GeoSeries([parent, *cores, *guides], crs=3857).to_crs(32610)
    metric_parent = series.iloc[0]
    triangles, edges = repair.triangle_graph(metric_parent)
    # Scoped research-only bound: the user's middle guide spans a wide join.
    old = repair.SETTINGS["max_cut_length_m"]
    try:
        repair.SETTINGS["max_cut_length_m"] = 1000
        proposal = repair.graph_partition(metric_parent, triangles, edges, list(series.iloc[1:4]))
    finally:
        repair.SETTINGS["max_cut_length_m"] = old
    if proposal is None:
        raise ValueError("No valid three-field partition supported by screenshot guides")
    if proposal["cuts"].difference(unary_union(list(series.iloc[4:])).buffer(30)).length > 1e-6:
        raise ValueError("Proposed cuts deviate more than 30 metric metres from guides")
    return metric_parent, proposal


def run(root, screenshot, out):
    root, screenshot, out = [Path(p).expanduser().resolve() for p in (root, screenshot, out)]
    if out.exists() or out == root or out in root.parents or (root in out.parents and out.parent != root):
        raise ValueError("Use a fresh separate sibling output directory")
    source = root / "polygon-review-2024/california_61_424"
    descriptors = root / "descriptor-review-2024/california_61_424"
    inputs = verify_inputs(source, descriptors, "california_61_424")
    inputs[str(screenshot)] = file_digest(screenshot)
    fields = gpd.read_parquet(source / "fields.parquet")
    fields["field_key"] = [field_key(c, i) for c, i in zip(fields.collection, fields.id)]
    key = field_key("ftw-s2-2024", "10SFH_0_0-8617")
    original = fields.loc[fields.field_key.eq(key)].geometry.iloc[0]
    parent = gpd.GeoSeries([original], crs=fields.crs).to_crs(3857).iloc[0]
    xmin, ymin, xmax, ymax = parent.bounds
    rgb = np.array(Image.open(screenshot).convert("RGB"))
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    y, x = np.where((b > 170) & (r < 100) & (g < 130))
    if not len(x):
        raise ValueError("No blue guide pixels found")
    # Visually matched orange outline bounds, excluding ~3 px stroke thickness.
    bbox = [400, 103, 877, 1036]
    guides, fits = [], []
    for mask in (y < 400, y >= 400):
        if mask.sum() < 20:
            raise ValueError("Both blue guide groups are required")
        slope, intercept = np.polyfit(x[mask], y[mask], 1)
        fits.append({"slope": float(slope), "intercept": float(intercept)})

        def coordinate(px):
            return (xmin + (px - bbox[0]) * (xmax - xmin) / (bbox[2] - bbox[0]),
                    ymax - (slope * px + intercept - bbox[1]) * (ymax - ymin) / (bbox[3] - bbox[1]))

        guides.append(LineString([coordinate(300), coordinate(1000)]))
    metric_parent, proposal = guided_partition(parent, guides)
    children, cuts = proposal["children"], proposal["cuts"]
    parent_hash = hashlib.sha256(original.wkb).hexdigest()
    registration = {"screenshot_sha256": file_digest(screenshot), "outline_pixel_bounds": bbox,
                    "pixel_blue_line_fits": fits, "method": "approximate north-up Web Mercator bounding-box alignment",
                    "registration_uncertainty_pixels": 5, "terminal_exclusion_band_web_mercator_m": 30,
                    "maximum_cut_guide_deviation_metric_m": 30, "max_total_cut_length_m": 1000}
    pid = repair.fingerprint({"parent": parent_hash, "registration": registration,
                              "children": [c.wkb_hex for c in children], "cuts": cuts.wkb_hex})[:24]
    neighbors = fields.loc[~fields.field_key.eq(key)].to_crs(32610).geometry
    audit = repair.neighbor_audit(metric_parent, unary_union(children), neighbors)
    window = json.loads((source / "provenance.json").read_text())["window"]
    boundary = gpd.GeoSeries([shape(window["geometry"])], crs=4326).to_crs(32610).iloc[0]
    context_complete = boundary.covers(metric_parent) and metric_parent.distance(boundary.boundary) >= 100
    record = {"proposal_id": pid, "repair_subtype": "split", "parent_keys": [key],
              "source_geometry_sha256": {key: parent_hash}, "metric_crs": "EPSG:32610",
              "children_wkt": [c.wkt for c in children], "cuts_wkt": cuts.wkt,
              "checks": proposal["checks"], "details": {"registration": registration,
              "total_cut_length_m": cuts.length, "coreless_fragment_reconnected_area_m2": proposal["coreless_fragment_reconnected_area_m2"]},
              "neighbor_audit": audit, "context_100m_complete": bool(context_complete),
              "approval_status": "pending", "applied": False,
              "child_descriptors": [polygon_descriptors(c) for c in children]}
    case = {"case_id": "10SFH_0_0-8617", "repair_subtype": "split", "parent_keys": [key],
            "proposal_ids": [pid], "status": "screenshot_guided_preview",
            "reason": "Two blue screenshot guides define three fields. Alignment is approximate; inspect exact cyan cuts before approval."}
    geometries = [{"proposal_id": pid, "role": "preview_child", "preview_index": i, "geometry": c}
                  for i, c in enumerate(children)]
    geometries.append({"proposal_id": pid, "role": "cut_set", "preview_index": -1, "geometry": cuts})
    geo = json.loads(gpd.GeoDataFrame(geometries, crs=32610).to_crs(4326).to_json())
    template_path = Path(repair.__file__).with_name("repair_review.html")
    run_id = repair.fingerprint({"inputs": inputs, "proposal": pid, "code": file_digest(Path(__file__)),
                                  "template": file_digest(template_path)})[:24]
    payload = {"run_id": run_id, "cases": [case], "proposals": [record], "previews": geo,
               "originals": json.loads(fields[["field_key", "id", "geometry"]].to_crs(4326).to_json()),
               "interpretation": {"deferred_boundary_completion": ["9142", "9100", "8713"]}}
    out.mkdir(parents=True)
    write_json(out / "proposals.json", [record])
    write_json(out / "registration.json", registration)
    write_json(out / "preview-geometries.geojson", geo)
    (out / "index.html").write_text(template_path.read_text().replace("__REPAIR_PAYLOAD__", json.dumps(payload, allow_nan=False).replace("<", "\\u003c")))
    (out / "guided-source.py").write_bytes(Path(__file__).read_bytes())
    (out / "partition-source.py").write_bytes(Path(repair.__file__).read_bytes())
    (out / "preview-template.html").write_bytes(template_path.read_bytes())
    for path, digest in inputs.items():
        if file_digest(path) != digest:
            raise ValueError(f"Changed input: {path}")
    write_json(out / "complete.json", {"completed_at": now(), "run_id": run_id,
               "input_sha256": inputs, "repairs_applied": 0, "application_authorized": False,
               "output_sha256": {p.name: file_digest(p) for p in out.iterdir() if p.is_file()}})
    print(json.dumps({"out": str(out), "proposal_id": pid, "child_areas_ha": [c.area / 10000 for c in children],
                      "total_cut_length_m": cuts.length, "checks": proposal["checks"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot_root")
    parser.add_argument("screenshot")
    parser.add_argument("--out_dir", required=True)
    args = parser.parse_args()
    run(args.pilot_root, args.screenshot, args.out_dir)
