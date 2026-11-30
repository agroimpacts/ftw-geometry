# Next steps for FTW geometry

How can field outlines help us describe agricultural systems and recognize map
errors? There are two linked strands of work: **test what the descriptors tell
us**, and **apply them to compare maps**. Both build on the
[2024 FTW pilot](research/descriptor-complementarity.md). The preprocessing and
within-window analyses are complete; the country-scale comparison has not been
run, and its country, season, and map set are still to be chosen.

## 1. Test which descriptors are informative

For agricultural systems, judge descriptors by the distinctions they reveal.
Start with the mix of field sizes, the amount of land mapped as fields, and
whether the fields are long, rectangular, compact, or have complex outlines.
Use orientation and spacing where the question is how fields are arranged.
Describe variation across spatial extents: the Bahia quadrants showed how a
site median can hide adjoining areas with very different field sizes.

For map quality, test whether descriptor changes correspond to particular
errors. Compare narrow-neck flags with reviewed false joins, and inspect
unflagged polygons to find merges that do not produce a neck. Use imagery or
reviewed boundaries where available to distinguish an error from a real field
shape. Test whether the signal persists within field-size bands and under
comparable outline processing. The pilot showed that elongation was resilient
to extra simplification while perimeter-based measures were more sensitive;
both can be useful, but they answer different questions.

The current elongation measure is the long-to-short side ratio of the smallest
enclosing rectangle. There is no separate ellipse-based eccentricity measure.
Test area-moment eccentricity on shapes where a spur stretches the enclosing
rectangle without changing much of the field's area distribution. Add it if it
reveals a distinction the existing measures miss. This and enlarging the
original FTW pilot windows are optional; neither blocks the map comparison.

## 2. Apply the descriptors to compare field maps

### Choose the maps, footprint, and scales

Start with one country, one year or season, and two or more field maps. Record
each map's dates, field definition, valid coverage, imagery resolution, and
polygon processing, including simplification and hole handling. Use the
intersection of valid coverage for the main comparison and report how much of
the country it represents. An area processed with no mapped fields contributes
zero to counts and coverage; an unprocessed area is missing.

A very-high-resolution (VHR) or other reviewed baseline is useful when
available, but is not required. If using one, check its provenance and inspect
imagery in contrasting areas. Otherwise compare the maps directly.

Choose local and intermediate extents that capture meaningful variation and
contain enough fields to summarize. The pilot's 5 and 10 km windows are
examples. Use larger blocks or agricultural regions to see whether local
differences persist or cancel, then summarize the full common footprint.
Select scales before ranking models and use identical units for every map.
For a grid, record its projection and origin and check whether shifting it
changes the main conclusions.

Assign whole fields by representative point for counts and shape measurements.
For coverage, clip all intersecting polygons to the valid part of each unit and
measure their union so overlaps count once. Use valid area as the denominator
for coverage and density, including partial blocks. Show field counts, flag
sparse shape summaries, and leave size and shape distributions undefined in
empty units. At larger extents, recompute distributions from the field records
rather than averaging smaller-block medians or distances.

### Compare distributions and explain the differences

| Measure | What to compare |
| --- | --- |
| **Coverage and density** | Percentage of valid area mapped as fields and fields per valid km². Read them together: similar coverage with fewer fields can indicate larger or joined polygons. |
| **Field area** | Cumulative distributions, quantiles, and shares below agreed thresholds. Show field-count and field-area weighting. Use Wasserstein distance on log area to summarize distribution differences. |
| **Elongation and rectangularity** | Compare separately and jointly, overall and within common size bands. A square and a long strip can both be highly rectangular. |
| **Circularity, solidity, and hull-perimeter ratio** | Report all three. They describe overall compactness, area missing from the convex hull, and excess boundary length, respectively. Interpret them together to distinguish long fields from indented or holey ones. |
| **Holes and narrow necks** | Compare hole frequency and hole-area fraction. For narrow necks, report flagged counts, the share of fields flagged, and the share of field area in flagged polygons, overall and by size. |

Compare maps as delivered first, so small-field omissions remain visible. Then
compare shape measures within common size bands and test whether differences
survive comparable outline processing. A map with similar elongation and
solidity but a higher hull-perimeter ratio has less excess boundary length.
Imagery can help show whether it missed real detail or was smoothed more.
Keep the measures separate so these distinctions remain visible.

Overlay distributions for all maps. Report pairwise distances, signed
differences in summaries such as the median or the small-field share, and paired
differences in coverage, density, and flag rates for the same blocks. Show
where differences occur and whether they persist as the extent grows. National
agreement can hide fields mapped too large in one region and too small in
another.

With a reviewed baseline, show how each map differs from it in the same places
and which is closer on each measure. Without a baseline, interpret combinations
of changes as evidence about particular improvements. Fewer narrow necks and
fewer unusually large fields, alongside more fields and similar coverage, are
consistent with fewer false joins. Fewer narrow necks alongside falling counts
and coverage could instead indicate omissions. More small fields could mean
better recovery or excess splitting. A distribution distance tells us how far
apart two maps are; it does not decide which is better.

Review the same locations across maps in blocks where the measures tell a
consistent story, where they disagree, and in some ordinary blocks. Use polygon
overlaps and available imagery or reviewed boundaries to investigate missed and
extra fields, splits, merges, and boundary displacement. For narrow necks,
sample flagged and unflagged fields in comparable size bands: flagged cases
show how often a neck marks a false join; unflagged cases show which merges it
misses. Record ambiguous cases and account for any oversampling of flagged
fields before estimating error rates.

## From the first run to reusable instructions

For the next session, confirm the country, season, map files, and whether a
baseline is available. Check the common footprint, then run the paired
comparison at local and intermediate extents in several contrasting farming
areas. Use that run and the field review to settle the size bands, sparse-unit
rules, and descriptor set. Before extending to the full footprint, check that
coverage, assignments, and summaries reconcile across extents, and that the
workflow handles empty and partially covered units. Check the conclusions at
broader extents and use spatial blocks to assess uncertainty in map contrasts.

Once the comparison has been run and checked, add a **map-comparison workflow**
to the [geometry analysis guide](geometry-analysis.md). Include a tested
example configuration and exact commands from inputs to outputs. Explain how
to specify map files, coverage masks, spatial units, and an optional baseline;
what tables and plots to expect; how to check the results; and how to review
and interpret differences. Cover direct map-to-map comparison as well as
comparison with a baseline. Keep study findings in the research reports, and
distinguish tested procedures from questions that still require research.
