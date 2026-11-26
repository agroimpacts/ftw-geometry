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

An earlier `complementarity-2024/` pass is preserved but superseded: logarithmic
rounding introduced tiny artificial rank ties (maximum Spearman difference about
0.000003). The canonical pass reuses raw ranks for monotonic transforms. Raw
associations and PCA conclusions were unaffected.

Validation checked artifact hashes, expected pair-table dimensions, independent
SciPy pooled/all-landscape reference associations, rank invariance and PCA variance
sums. The geometry suite passes 66 tests, including PCA orthonormality, constant
feature and insufficient-row checks.

## Outstanding

The next check is whether the same fields continue to rank differently after
controlled changes to their outlines, especially simplification and hole
handling. That matters most for the perimeter-based measures. Alternative
window scales and spatial-block uncertainty remain open. Regional gap, density
and coverage, reference accuracy and Chamfer are separate analyses.

The bounded-sample correlation tool documented in the general geometry guide was
not used here: it requires a common metric CRS and block settings. This pilot's
zone-specific CRSs and deliberately inference-free first pass instead use the
full-table descriptive entry points `analyze_descriptor_pilot` and
`report_descriptor_pilot`. See the [pilot specification](../descriptor-pilot.md).
