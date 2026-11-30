# Published-map descriptor associations: initial pilot

Which measurements tell us whether mapped fields are long and narrow, fill
their overall outline, or have intricate boundaries? This pilot describes the
published 2024 polygons. Its first analysis ran on 2026-11-13; the interpretation
and window comparisons below use the same frozen sample.

## What the outlines show

**A field can be very rectangular without being compact.** In California,
`10SFH_0_0-26919` fills 96% of its enclosing rectangle and is convex, yet its
circularity is only 0.178. The enclosing rectangle is nearly 16 times as long as
it is wide. The low circularity here comes from the long, narrow outline:
there are no holes, and the polygon and its hull have the same perimeter.
Rectangularity measures how well a field fills a rectangle; elongation tells us
what kind of rectangle it fills.

**A field can fill its hull and still have a long boundary.** In Bahia,
`23LMH_0_0-8444` occupies 95% of its hull, but the hull perimeter is only 62%
of the full boundary length. Eleven holes remove less than 2% of the area inside
the outer ring and contribute about 2.5 km of its 9.35 km total boundary. In the
Netherlands, `31UFT_0_0-2692` has similarly high solidity (0.971) and a low
hull-perimeter ratio (0.760), but has no holes. Its exterior alone is about
317 m longer than the hull perimeter. The perimeter ratio picks up both kinds
of extra boundary length; the hole count and hole perimeter distinguish them.

**The reverse disagreement is also possible.** Another Dutch field,
`31UFT_0_0-3318`, occupies only 69% of its hull, while its boundary is only about
5 m longer than the hull's 606 m perimeter. Its enclosing rectangle is nearly
20 times as long as it is wide. In such a narrow outline, appreciable area can
lie between the field and the hull without adding much boundary length.

These fields come from the disagreement review index, where the IDs locate
their exact outlines. They were selected because their ranks disagree, so they
show what the measures can distinguish, not how often the shapes occur or
whether the outlines are correct. Circularity combines the effects:
it is hull circularity multiplied by solidity and the square of the
hull-perimeter ratio. A useful working set for reading maps is therefore
elongation and rectangularity for overall form, solidity for area missing from
the hull, and the hull-perimeter ratio for extra boundary length. Circularity
remains useful as a summary, and hole measures help explain individual cases.
This is a starting set for interpretation, not a validated minimum.

## Population and methods

All 59,350 assigned primary fields, with unique collection-qualified identities,
were analyzed. The 69 user-selected pivot diagnostic fields were excluded.
There are 40 pooled/landscape/size groups and 9,600 pair-table rows for 16
numeric/boolean descriptors under raw and log1p representations. Pearson and
Spearman use every finite pair, not sampled reservoirs. Strictly monotone
transforms reuse original ranks to avoid artificial floating-point log ties.
Undefined correlations remain blank. Raw axial orientation and its ambiguity
flag are excluded from linear association/PCA features.

Size bands are <0.1 ha, 0.1–1 ha, 1–10 ha and >=10 ha. Size-stratified analyses
are exploratory conditional relationships, not size-independent causal effects.
Availability records constants, finite counts and nonzero counts. Window
availability retains the empty Rwanda window, which has no field descriptors.

PCA uses circularity, log1p elongation, solidity, rectangularity, convex-hull
index and hole-area fraction, with complete cases and within-group population-SD
standardization. Constants are dropped explicitly; 39 groups have PCA results,
one has insufficient rows. Outputs called weights are eigenvector coefficients,
not correlation loadings. Signs are fixed for reproducibility, not interpretation.
Supporting dimensions, area and binary flags are deliberately absent from PCA.

## Initial results

| Descriptor pair | Pooled Spearman | Range across seven landscapes |
| --- | ---: | ---: |
| Circularity / elongation | -0.570 | -0.733 to -0.430 |
| Solidity / rectangularity | 0.715 | 0.638 to 0.860 |
| Solidity / convex-hull index | 0.610 | 0.353 to 0.797 |
| Circularity / rectangularity | 0.463 | 0.230 to 0.740 |

These associations show overlap but do not establish universal interchangeability.
Pooled circularity/elongation associations within size bands range from -0.615
to -0.386. Pooled shape PCA explains 50.9% with PC1, 70.3% with the first two,
and 86.8% with the first three. That is not proof that three descriptors suffice,
nor that every retained feature adds scientific value.

Cambodia and Vietnam contribute 82.6% of fields, so pooled results heavily reflect
those landscapes. Bahia has only 224 primary fields; Rwanda has 645 detected
fields and one empty window. User visual review indicates many Rwanda false
negatives. Descriptor relationships are conditional on what the map detected.

Holes occur in 894 primary fields (1.5%); narrow-neck flags in 494 (0.83%). These
rare features need targeted visual interpretation, not automatic removal. The
published hole-fill, size-filter and simplification rules affect their prevalence.
Circularity, rectangle ratios and hull ratios also have known algebraic relations;
empirical correlation cannot remove those mathematical dependencies.

## Do the relationships hold across windows and field sizes?

Giving each nonempty window one rank correlation, rather than pooling its
fields with all the others, shows how much the relationships vary. Circularity
and elongation are strongly opposed in the Dutch window `netherlands_61_578`
(−0.825), but essentially unrelated in `bahia_35_867` (0.005). Solidity and the
hull-perimeter ratio are positively associated in every nonempty window, but
range from 0.172 to 0.842. The weak end of that range occurs in the same Dutch
window as the two solidity–perimeter disagreements above.

| Descriptor pair | Pooled Spearman | Median across 20 windows | Window range | Range across four pooled size bands |
| --- | ---: | ---: | ---: | ---: |
| Circularity / rectangularity | 0.463 | 0.457 | −0.120 to 0.746 | 0.343 to 0.553 |
| Circularity / elongation | −0.570 | −0.516 | −0.825 to 0.005 | −0.615 to −0.386 |
| Solidity / hull-perimeter ratio | 0.610 | 0.546 | 0.172 to 0.842 | 0.519 to 0.685 |

The size-band comparisons use the bins above, pooling fields within each band.
The window comparisons use every assigned field within each original 10 km
window and take the median across windows without weighting by field count.
The empty Rwanda window has no field ranks. These comparisons describe
variation in the pilot; they do not separate size from geography, test changes
in window scale, or provide confidence intervals.

## Sensitivity to simplifying outlines and filling holes

We remeasured the same assigned fields in their original metric CRSs after
applying each change separately: per-polygon topology-preserving simplification
at 2.5, 5 and 10 m, or filling interior rings with area strictly below 20 or
100 m². This simplification does not preserve shared edges between independently
processed polygons; the experiment concerns per-field descriptors, not the
topology or coverage of a remade map. The inputs are the final published
outlines, so none of the treatments can recover detail already removed in
production or establish what the original processing changed.

Within each comparison group, ranks use the same paired fields and average
ranks for ties. The highest and lowest quartiles are defined by percentile
ranks above 0.75 and at or below 0.25; ties can make these sets smaller or
larger than a quarter of the group. Size bands are based on baseline area.
The Bahia diagnostic is summarized separately, and the empty Rwanda window
has no ranks. For the reviewed examples we also track the signed difference
between each field's two descriptor ranks within its landscape.

All simplified primary outlines remain valid single polygons with their
original number of holes. That does not mean the outlines are unchanged:
field area moves by more than 10% for 103 fields at 2.5 m, 5,238 at 5 m,
and 23,622 at 10 m. The 20 m² rule has no effect because there are no
remaining holes that small. The 100 m² rule fills 342 of the 1,602 remaining
holes, in 231 primary fields (0.39% of the sample). That is a limited change
to this already-cleaned release, not evidence that hole handling is
unimportant on raw outlines. Among those 231 fields, median circularity
increased by 0.040, and 25 lost their narrow-neck flag. The pooled rank
correlations for the five shape measures below all stayed above 0.999 after
hole filling.

Simplification had a much larger effect. At 2.5 m, elongation retained 98%
of its original top-ranked quarter, circularity retained 73%, and the
hull-perimeter ratio retained 54%. At 5 m, the rank correlation for the
hull-perimeter ratio was 0.185 among fields under 0.1 ha, compared with
0.848 among fields of 10 ha or more. Rectangularity and solidity also held
up much better in the largest size band. After 5 m simplification, about
58% of primary polygons had solidity numerically equal to one, so a
distinct highest-solidity quarter is no longer a useful summary there.

| Descriptor | Rank correlation at 2.5 m, pooled | Rank correlation at 5 m, pooled | Median across windows at 5 m | Rank correlation at 10 m, pooled |
| --- | ---: | ---: | ---: | ---: |
| Elongation | 0.994 | 0.979 | 0.993 | 0.949 |
| Rectangularity | 0.970 | 0.904 | 0.972 | 0.803 |
| Solidity | 0.889 | 0.708 | 0.863 | 0.543 |
| Circularity | 0.893 | 0.816 | 0.914 | 0.714 |
| Hull-perimeter ratio | 0.663 | 0.493 | 0.669 | 0.387 |

These are Spearman correlations between each descriptor before and after
simplification, rather than correlations between different descriptors.

The examples show where the interpretation holds and where it changes.
The California field `10SFH_0_0-26919` stays extremely elongated (15.75)
under every treatment, though its rectangularity falls from 0.956 to 0.821
after 5 m simplification. Bahia's `23LMH_0_0-8444` still has all eleven holes
after 10 m simplification, and filling holes under 100 m² removes only one,
reducing its hole boundary from 2,505 to 2,468 m. Its low hull-perimeter
ratio still reflects substantial extra boundary length. In contrast, the
Dutch field `31UFT_0_0-2692` has no holes, and 2.5 m simplification raises its
hull-perimeter ratio from 0.760 to 0.978 and circularity from 0.439 to
0.729, with almost no change in elongation. For this field, the original
disagreement between high solidity and a low hull-perimeter ratio depends on
detail in the exterior outline. Across all 105 selected disagreements,
the median absolute rank gap fell from 82 percentile points to 66 at 2.5 m,
60 at 5 m, and 52 at 10 m. None reversed direction at 2.5 m; nine reversed
at 5 m and eight at 10 m. These counts describe the selected examples,
not the prevalence of disagreements in the pilot population.

For comparisons between maps, **start with elongation**, and use
rectangularity alongside it when the field sizes and processing are
comparable. Solidity, circularity and the hull-perimeter ratio add useful
detail when reading individual outlines, but compare their distributions
or extremes only with the processing settings and field-size mix in view.
In particular, a low hull-perimeter ratio can tell us where a published
boundary is intricate; its rank is not a stable measure of intrinsic
landscape complexity across differently simplified maps.

## How much does the part of the landscape we sample matter?

The center of a site often gives a similar picture to the whole 10 km window,
but it can miss important local variation. Across the 20 sites with mapped fields
in both extents, the median field area in one extent was typically 1.11 times
that in the other (larger divided by smaller). In `bahia_41_861`, however, the
median was 2.02 ha in the full window and 12.65 ha in the center. The northwest
quadrant had a median of 100.47 ha across 21 fields; the southwest quadrant
had a median of 0.68 ha across 39 fields. The center's shift toward larger
fields captures only part of a heterogeneous site.

Counts and shape can also tell different stories. In `cambodia_47_121`, the
northwest and northeast quadrants held 5,672 and 1,258 mapped fields, respectively,
despite having the same area. Across all four quadrants, median field area was
0.20–0.25 ha and median rectangularity was 0.802–0.824. In this case, a quadrant
captures broadly similar field sizes and shapes while giving a very different
impression of how densely the map is populated with fields.

| Measure | Typical center-to-full change | Typical within-site quadrant range | Landscape pairs that kept their ordering |
| --- | ---: | ---: | ---: |
| Mapped field density, fields/km² | 1.13 | 4.84 | 19 of 21 |
| Median field area, ha | 1.11× | 0.68 | 18 of 21 |
| Median elongation | 0.048 | 0.336 | 12 of 21 |
| Median rectangularity | 0.006 | 0.046 | 14 of 21 |
| Median circularity | 0.012 | 0.051 | 13 of 21 |
| Median hull-perimeter ratio | 0.006 | 0.037 | 12 of 21 |
| Median solidity | 0.004 | 0.018 | 8 of 21 |

The changes and ranges are medians across sites. The center-to-full change
is absolute, except for field area, which uses a fold change. Density includes
empty squares as zero; field descriptors are undefined there. For the last
column, each landscape is represented by the median of its available site
values, so a site with 12,000 fields does not outweigh a site with 120.
An ordering counts as stable only if the difference has the same nonzero
sign at both extents, with all sites included and after omitting each site
in either landscape in turn. For example, the sampled Cambodian sites
consistently had smaller and less elongated mapped fields than the Dutch
sites. In contrast, Bahia's sampled field sizes ranked below California's
using the full sites (3.65 versus 6.49 ha), but above them using the centers
(12.65 versus 5.94 ha).

The Rwanda site with no mapped fields remains in the counts, and another
Rwanda center has only two fields. These are descriptive checks on the
existing sites, not independent landscape replicates or estimates of accuracy.
**Field size and mapped density gave the most repeatable landscape contrasts
in this pilot.** Elongation was robust to simplifying individual polygons,
but that does not make its landscape ranking robust to the locations sampled.

## Artifacts and validation

Canonical directory:
`~/working/ftw/metrics/descriptor-pilot/ftw2e-descriptor-pilot-v1/complementarity-2024-stable-ranks/`.
Start with `README.md`, `spearman-by-landscape.png` and `pooled-pca-variance.png`.
CSVs contain distributions, availability, pair counts/associations, PCA weights,
variance/status and within-zone rank-disagreement candidates for subsequent map
review. Candidates are selected from the existing sample, not added observations.

The examples above can be located in
`disagreement-review-2024/index.html` under the same pilot root. For the window
comparisons, group `descriptor-review-2024/primary-descriptors.parquet` by
`window_id`, compute Spearman correlations within each group, and summarize
the 20 resulting correlations per pair. All 93 unique fields in the
disagreement index and all 28 fields stored in single-component MultiPolygon
containers were remeasured in the standalone package. Their saved schema-3
values reproduced exactly.

The preprocessing comparison is in `preprocessing-sensitivity-2024-v1/` under
the pilot root. It contains per-field values, change and rank summaries by
window and baseline size, and a separate table for the 105 reviewed descriptor
pairs. All 59,350 primary fields and 69 separate diagnostic fields were
measurable in every run. Baseline primary values and the original review ranks
were checked against the frozen tables. A separate calculation verified the
input and output hashes, pooled rank correlations, geometry validity, and
hole counts. Reproduce the run in a fresh sibling directory:

```sh
pilot=~/working/ftw/metrics/descriptor-pilot/ftw2e-descriptor-pilot-v1
uv run --locked python -m research.geometry.analyze_preprocessing_sensitivity \
  "$pilot/descriptor-review-2024" "$pilot/disagreement-review-2024" \
  --out-dir "$pilot/preprocessing-sensitivity-2024-rerun"
```

The within-window comparison is in `window-scale-2024-v1/` under the pilot
root. It records 126 square summaries (one full window, one central square and
four quadrants per site), 59,350 field assignments, and the landscape contrasts
with and without each site. Fields are assigned with representative points in
the original metric CRS; points on a shared quadrant edge go east or north,
and the center includes its boundary. The central square overlaps the
quadrants and is a separate comparison. Field outlines and their existing
descriptors are unchanged. We independently reproduced assignments from the
original extracts and retrieval audits, and medians from the frozen primary
descriptor table.

```sh
uv run --locked python -m research.geometry.analyze_window_scale \
  "$pilot/descriptor-review-2024" "$pilot/polygon-review-2024" \
  --out-dir "$pilot/window-scale-2024-rerun"
```

An earlier `complementarity-2024/` pass is preserved but superseded: logarithmic
rounding introduced tiny artificial rank ties (maximum Spearman difference about
0.000003). The canonical pass reuses raw ranks for monotonic transforms. Raw
associations and PCA conclusions were unaffected.

Validation checked artifact hashes, expected pair-table dimensions, independent
SciPy pooled/all-landscape reference associations, rank invariance and PCA variance
sums. The geometry suite passes 66 tests, including PCA orthonormality, constant
feature and insufficient-row checks.

The bounded-sample correlation tool documented in the general geometry guide was
not used here: it requires a common metric CRS and block settings. This pilot's
zone-specific CRSs and deliberately inference-free first pass instead use the
full-table descriptive entry points `analyze_descriptor_pilot` and
`report_descriptor_pilot`. See the [pilot specification](../descriptor-pilot.md).

## Next steps

The [research and map-comparison plan](../next-steps.md) explains how these
findings inform the next study and how the tested procedure will become a
reusable workflow.
