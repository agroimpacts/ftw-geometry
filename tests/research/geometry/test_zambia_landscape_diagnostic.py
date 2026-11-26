import io
import json
import re
import shutil
import subprocess
from typing import ClassVar

import geopandas as gpd
import numpy as np
import pyarrow.parquet as pq
import pytest
from shapely.geometry import box

from research.geometry.prepare_zambia_landscape_diagnostic import (
    METRIC_CRS,
    SnapshotReader,
    extract_window,
    review_html,
    south_window,
)


def test_south_window_geometry_and_explicit_review_status():
    metric, feature = south_window(30.4696752, -10.2599705)
    from pyproj import Transformer

    x, y = Transformer.from_crs(4326, METRIC_CRS, always_xy=True).transform(
        30.4696752, -10.2599705
    )
    assert metric.area == pytest.approx(1e8)
    assert metric.bounds == pytest.approx((x - 5000, y - 10500, x + 5000, y - 500))
    assert feature["properties"]["role"] == "diagnostic"
    assert not feature["properties"]["include_in_primary_statistics"]
    assert "awaiting" in feature["properties"]["approval_status"]
    with pytest.raises(ValueError):
        south_window(30.0, -10.0, side_m=np.nan)


def test_bounded_scan_retains_source_bytes_ids_and_attributes(tmp_path):
    source = tmp_path / "source.parquet"
    fields = gpd.GeoDataFrame(
        {
            "field_row_id": [100, 101, 102, 103],
            "area_ha": [0.1, 0.2, 0.3, 0.4],
            "remove_water_false_positive": [False, False, True, False],
        },
        geometry=[
            box(0, 0, 1, 1),
            box(4, 4, 6, 6),
            box(5, 5, 8, 8),
            box(20, 20, 21, 21),
        ],
        crs=4326,
    )
    fields.to_parquet(source, row_group_size=2)
    parquet = pq.ParquetFile(source)
    table, counts = extract_window(parquet, box(4.5, 4.5, 5.5, 5.5))
    assert table["field_row_id"].to_pylist() == [101, 102]
    assert table["remove_water_false_positive"].to_pylist() == [False, True]
    assert table["source_row_group"].to_pylist() == [0, 1]
    assert table["source_row_in_group"].to_pylist() == [1, 0]
    assert (
        table["geometry"].to_pylist()
        == pq.read_table(source)["geometry"].to_pylist()[1:3]
    )
    assert sum(c["scanned_rows"] for c in counts) == 4
    assert json.loads(table.schema.metadata[b"geo"])["primary_column"] == "geometry"
    with pytest.raises(ValueError, match="max_fields"):
        extract_window(parquet, box(-1, -1, 30, 30), max_fields=1)
    with pytest.raises(ValueError, match="row scan limit"):
        extract_window(parquet, box(-1, -1, 30, 30), max_scan_rows=2)
    with pytest.raises(ValueError, match="No intersecting"):
        extract_window(parquet, box(30, 30, 31, 31))


def test_snapshot_reader_enforces_identity_budget_and_exact_range(monkeypatch):
    identity = {"url": "https://example.org/data", "size_bytes": 10, "etag": '"frozen"'}
    reader = SnapshotReader(identity, 5)

    class Response(io.BytesIO):
        status = 206
        headers: ClassVar[dict] = {"Content-Range": "bytes 0-3/10", "ETag": '"frozen"'}

    def open_request(request, timeout):
        assert request.get_header("If-match") == '"frozen"'
        assert request.get_header("Range") == "bytes=0-3"
        return Response(b"abcd")

    monkeypatch.setattr("urllib.request.urlopen", open_request)
    assert reader.read(4) == b"abcd"
    assert reader.transferred == 4
    with pytest.raises(ValueError, match="budget"):
        reader.read(2)
    reader.seek(0)
    reader.max_bytes = 20
    Response.status = 200
    with pytest.raises(ValueError, match="identity or exact range"):
        reader.read(4)


def test_review_map_is_exact_source_outline_review_not_analysis():
    _, window = south_window(30.4696752, -10.2599705)
    fields = gpd.GeoDataFrame(
        {"field_row_id": [7], "area_ha": [1.0]},
        geometry=[box(30.46, -10.3, 30.47, -10.29)],
        crs=4326,
    )
    page = review_html(window, fields, "../bahia/review.html")
    assert "window approval" in page
    assert "source area" in page
    assert "pmtiles" not in page
    assert '"field_row_id": 7' in page
    assert "../bahia/review.html" in page


def test_review_map_javascript_initialization_and_outline_toggle():
    command = (
        ["node", "-"]
        if shutil.which("node")
        else ["osascript", "-l", "JavaScript", "-"]
    )
    if not shutil.which(command[0]):
        pytest.skip(
            "JavaScript runtime required for review-map initialization regression"
        )
    _, window = south_window(30.4696752, -10.2599705)
    fields = gpd.GeoDataFrame(
        {"field_row_id": [7], "area_ha": [1.0]},
        geometry=[box(30.46, -10.3, 30.47, -10.29)],
        crs=4326,
    )
    script = re.findall(
        r"<script>(.*?)</script>", review_html(window, fields, "bahia.html"), re.DOTALL
    )[0]
    stub = """
let removed=0,added=0,fitted=0;
const elements={outlines:{},status:{}};
const boundsStub={extend:()=>{},pad:()=>boundsStub};
var document={getElementById:k=>elements[k],createElement:()=>({})};
function layer(){return {addTo:()=>{added++;return layer()},bindPopup:()=>layer(),getBounds:()=>boundsStub,getLatLng:()=>[0,0]}}
var L={map:()=>({fitBounds:()=>{fitted++},removeLayer:()=>{removed++}}),tileLayer:layer,geoJSON:layer,marker:layer};
"""
    assertions = """
if(fitted!==1||elements.status.textContent!=='Source polygons loaded: 1')throw Error('initialization failed');
elements.outlines.onchange({target:{checked:false}});
if(removed!==1)throw Error('outline hiding failed');
const before=added;elements.outlines.onchange({target:{checked:true}});
if(added!==before+1)throw Error('outline restore failed');
"""
    result = subprocess.run(
        command,
        input=stub + script + assertions,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
