# Lubushi and Bahia landscape illustration

Completed **2026-11-15**, after the user approved the exact Lubushi review window.
Canonical comparison artifacts:
`~/working/ftw/metrics/landscape-illustrations/lubushi-bahia-2024-v3/`.
Open `index.html` for the figures, regional tables and maps of both windows.

## Question and scope

The user selected the area just south of **Lubushi Mission, Zambia**, to examine
mapped chitemene field characteristics, and the existing **Bahia pivot diagnostic**
as a counterpart. The expectation is that both may have relatively high field
circularity, while differing substantially in field size. We examine full
size/shape distributions and the other regional descriptors rather than compare
only two averages.

These are deliberately selected illustrations from different mapping products.
They remain separate from the 21 primary FTW pilot windows and cannot establish
representative differences between farming systems, countries or model methods.
Window review comes before descriptor calculation and comparison. The user's
confirmation of chitemene context is qualitative evidence, not an accuracy score.

## Approved Zambia window

OpenStreetMap identifies Lubushi Mission as node **9372107435**, at approximately
**30.4696752°E, 10.2599705°S**. The source query is snapshotted, with OSM attribution
and its ODbL notice. This is a geocoded locality, not a surveyed mission boundary.

The proposal is a **10 × 10 km square in EPSG:32736**, centered on the mission's
easting, with its northern edge **500 m grid-south** of the locality point. Thus
the center is 5.5 km grid-south and the southern edge 10.5 km grid-south. No shape
measure, field count or other outcome was used to optimize the window. The user
confirmed this exact outline before descriptor calculation.

Its center is approximately **30.46928°E, 10.30967°S**; geographic bounds are
30.42329–30.51526°E and 10.26413–10.35520°S. The geographic outline is densified
along metric edges, rather than approximating a 10 km window with degree offsets.

Preparation artifacts are saved separately from the FTW pilot:
`~/working/ftw/metrics/landscape-illustrations/mapping-africa-zambia-lubushi-2024-v1/window-review/`.
`review.html` shows the proposed boundary, mission marker and exact source polygon
outlines over date-variable imagery, and links to the existing Bahia descriptor
map. Popups show the source `field_row_id` and source `area_ha`; those are not newly
computed common-schema descriptors.

The completed extraction contains **5,613 intersecting polygons**, of which
**5,559** have their metric representative point inside the proposed window.
All are single Polygons and valid in both source and measurement CRSs. All **17
artifact hashes** verify. Preparation transferred 1,598,643,460 bytes, including
attributes from the six intersecting row groups, within the 2 GB budget. The
frozen extraction retains its original review-stage approval status; the separate
comparison `approval.json` records user confirmation and the exact window hash.
The saved extraction-code snapshot precedes an import-order-only formatting change.

## Mapping Africa source audit

The mapping site and repository currently identify **Zambia 2024 v4**. The year
matches the FTW pilot, although the imagery and production methods differ.
The source GeoParquet is:

<https://mappingafrica.s3.us-west-2.amazonaws.com/croplands/geoparquet/zambia_2024_v4.parquet>

The object inspected on 2026-11-15 has:

- 7,732,846 records in eight row groups; source geometry is EPSG:4326 WKB.
- Size 1,702,904,591 bytes; last modified 2026-08-15.
- ETag `"a8ae772789aeee41aa98c89c74d8f107-204"`. This multipart ETag is an identity
  guard, not a verified whole-object checksum.
- Source properties including area/perimeter, compactness, shape index, tile and
  polygon IDs, `field_row_id`, and water-overlap/filter indicators. Preserve them;
   recompute our schema-3 measures separately rather than assuming
  identically named measures share formulas and CRS choices.

The GeoParquet has no bounding-box row-group statistics. Extraction therefore
explicitly scans all geometry column chunks (about 1.15 GB compressed), in bounded
row groups and 25,000-geometry filtering batches. Other attributes are requested
only from intersecting groups. An ETag-conditional reader enforces exact HTTP
ranges and a 2 GB transfer cap; the scan also caps source rows and selected records.
Only intersecting polygons are persisted, with original geometry bytes and all
source attributes, plus source row-group/row-position lineage. No repair, size
filter, water re-filtering or clipping is applied.

The public PMTiles have generalized/dropped geometry and report a different
feature count from the GeoParquet. They are suitable for navigation, not common
descriptor measurement or exact polygon review. The prepared review therefore
uses extracted GeoParquet geometry, not vector-tile geometry.

### Provenance and use conditions

Freeze the Mapping Africa `README.md`, `config.js` and `LICENSE` at repository
commit `118eafa3784b3f0b0c1832e0e01fa616db3e4146`. The README Usage section specifies
the **Planet NICFI participant license agreement** for the maps, while the repository
LICENSE separately contains **CC BY-SA 4.0**. Retain both notices and confirm
applicable data terms before redistributing derived products. Source snapshots
do not establish new license rights.

The README cites Xiong et al. (2026), *High-resolution remote sensing reveals
medium-scale farms at the frontiers of agricultural change in Africa*, for the
current Zambia maps, and requests citation of the Mapping Africa dataset
(Estes et al., 2026). It warns about false positives, under-segmentation and
between-year inconsistency. Detailed size thresholds, boundary simplification,
hole treatment and local completeness still require verification; record those
limits rather than attributing differences solely to farming systems.

## Comparison methods

1. Audit validity, multipart structure, IDs, duplicate geometry and extraction
   edges. Stop for an explicit policy if common descriptors cannot measure some
   polygons; do not silently drop or repair them.
2. Assign complete fields by representative point in each suitable metric CRS.
   Recompute schema-3 descriptors for Zambia and reuse the frozen Bahia values.
3. Generate the same regional profiles for both windows: all shape descriptors,
   size, count- and area-weighted summaries, holes/narrow necks, orientation,
   density, coverage/overlap and edge-guarded positive spacing. Keep datasets and
   source IDs separate; retain the existing FTW primary results unchanged.
4. Compare joint size/circularity distributions, quantiles and maps. Distinguish
   circularity from solidity/rectangularity and from apparent agricultural-system
   labels. Include incomplete detection, extraction rules and imagery-date limits.

The repair-agent pilot and geometry–segmentation performance studies remain staged
separately. No segmentation-quality conclusion follows from shape values alone.

Zambia source properties are namespaced with `source_` so its existing area,
perimeter and shape measures cannot overwrite the newly calculated common
descriptors. Source IDs are qualified by `mapping-africa-zambia-2024-v4`.
Bahia's complete frozen descriptor values are reused. Both map pages use shared
color scales calculated from these two illustrations only; primary FTW maps and
their scales remain unchanged. The regional method is the same as the
[21-window study](regional-landscape-profiles.md), including 50/100/250 m
edge-guarded positive spacing and its conditional/censoring limitations.

## Findings

| Measurement | Lubushi | Bahia diagnostic |
| --- | ---: | ---: |
| Assigned mapped fields | 5,559 | 69 |
| Median field area (ha) | 0.157 | 35.165 |
| Field-area interquartile range (ha) | 0.088–0.297 | 1.979–121.103 |
| Mean field area (ha) | 0.298 | 83.719 |
| Area-weighted mean field area (ha) | 1.279 | 224.813 |
| Median circularity | 0.748 | 0.435 |
| Circularity interquartile range | 0.568–0.846 | 0.373–0.532 |
| Area-weighted mean circularity | 0.528 | 0.473 |
| Median elongation | 1.460 | 1.254 |
| Median solidity | 0.980 | 0.824 |
| Median rectangularity | 0.736 | 0.616 |
| Median convex-hull index | 0.996 | 0.940 |
| Fields with holes (%) | 3.81 | 23.19 |
| Narrow-neck flags (%) | 4.16 | 5.80 |
| Mapped coverage of entire window (%) | 16.54 | 70.12 |
| Assigned fields per km² | 55.59 | 0.69 |

The median mapped field in the Bahia window is about **225 times larger** than
the median in Lubushi. Lubushi's field-count distribution is concentrated in
small, relatively compact polygons. Its larger area-weighted mean and lower
area-weighted circularity show that larger, less compact polygons contribute
disproportionately to mapped field area.

The expectation of similarly high **window-level circularity** is not supported
by these full-population summaries. Bahia contains a mixture of shapes, and even
several visually circular large pivots have moderate or low circularity when all
their boundaries are counted. This is a useful distinction between the overall
envelope of a field and the complexity within its mapped boundary.

### Why circular pivots can have low circularity

Schema-3 circularity uses `4π × area / perimeter²`, with holes included in the
perimeter. Long, narrow interior gaps can add substantial perimeter while removing
little area. Connections from a gap to the outside also add exterior perimeter.

For interpretation we calculated a supplementary, exact decomposition:

**circularity = convex-hull circularity × solidity × convex-hull index²**.

This follows directly from the existing definitions. It preserves the original
measure and separates hull shape, missing area relative to the hull, and excess
boundary length. `boundary-components.csv` records the components for every field,
alongside interior boundary length and an explicitly supplementary outer-ring
circularity diagnostic. None replaces the common descriptor.

The eight largest Bahia polygons, selected **by area only**, illustrate the issue:

- Their areas range from 318.6 to 333.7 ha and their convex-hull circularities are
  all approximately **0.999**.
- Their standard circularities range from **0.211 to 0.811**.
- Holes occupy about **0.15–2.56%** of their enclosed areas, but contribute
  **7.3–41.0%** of total boundary length. Exterior indentations matter as well.
- For example, `23LMH_0_0-7526` has circularity **0.402**, versus an outer-ring
  diagnostic of **0.918**. Internal boundaries make up **33.3%** of its perimeter.

`bahia-boundary-examples.png` shows the original outlines, holes and convex hulls.
All 69 Bahia fields remain in the regional statistics; these examples were not
used to replace windows, filter fields or obtain a preferred result. Whether the
interior gaps represent actual management features or mapping errors needs separate
evidence. Shape measures alone do not resolve that question.

### Spacing and coverage

At a 100 m search radius, Lubushi has 5,329 complete-context fields, with 5,238
observed positive gaps and 91 radius-censored observations. Bahia has 59 eligible
fields, 58 observed and one censored. Median observed positive gaps are **11.1 m**
and **52.5 m**, respectively. Results for 50 and 250 m are retained with changing
edge eligibility; observed summaries exclude censored fields and touching or
overlapping neighbors. Coverage and spacing both depend on mapping completeness.

Neither selected population has repeated normalized geometry, and neither window
has positive-area polygon overlaps. No clipping of field shapes, duplicate
resolution, water filtering, stitching or repair was performed.

## Validation

- **82 geometry/research tests pass**. All **46 comparison output hashes** and
  **nine recorded input hashes** verify.
- All common Bahia descriptor values match the frozen inputs exactly.
- Independent calculations reproduce **96** regional means, medians and
  area-weighted means; source-area/descriptor name collisions are covered by tests.
- Sampled remeasurement checks cover ten fields; independent coverage checks cover
  both union and summed areas in each window; brute-force checks cover ten gaps.
- The original FTW regional study's **217 artifact hashes** still verify.
- Comparison manifests preserve input hashes, code snapshots, the approved window
  hash and output hashes. Earlier `lubushi-bahia-2024-v1/` and `-v2/` passes are
  preserved; v3 adds the legible boundary-example layout without changing the
  common descriptors or regional values.

## Reproduce the review preparation

```sh
uv run python -m research.geometry.prepare_zambia_landscape_diagnostic \
  --out_dir ~/working/ftw/metrics/landscape-illustrations/mapping-africa-zambia-lubushi-2024-v1/window-review \
  --bahia_map ~/working/ftw/metrics/descriptor-pilot/ftw2e-descriptor-pilot-v1/descriptor-review-2024/bahia_45_871_pivots_w35km/review.html
```

Use a fresh output directory. The completion manifest denotes completion of
**review preparation**, not approved window selection or a completed assessment.

## Reproduce the approved comparison

```sh
uv run python -m research.geometry.compare_landscape_illustrations \
  ~/working/ftw/metrics/landscape-illustrations/mapping-africa-zambia-lubushi-2024-v1/window-review \
  ~/working/ftw/metrics/descriptor-pilot/ftw2e-descriptor-pilot-v1 \
  --out_dir ~/working/ftw/metrics/landscape-illustrations/lubushi-bahia-2024-v3 \
  --approve_window
```

Use a fresh output directory and the already approved extraction. No further
country download is needed. Main outputs are `regions.csv`/`.parquet`,
`gap-sensitivity.csv`, `size-circularity.png`, `descriptor-profiles.png`,
`landscape-profiles.png`, `boundary-components.csv`, `bahia-boundary-examples.png`,
per-window descriptors/maps, `approval.json` and `complete.json`.
