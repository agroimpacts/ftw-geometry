# ftw-geometry

What can field outlines tell us about agricultural landscapes? `ftw-geometry`
measures field size, shape, holes and orientation from existing polygons and
summarizes their spatial arrangement. It does not require an FTW model.

Install the package from this checkout with `uv pip install .`. For development
and to run the pilot commands, use `uv sync --locked` and `uv run python -m pytest`.
The optional `visualization` extra enables plots when installing the package on
its own.

```python
from ftw_geometry.core.descriptors import describe_polygons

# fields is a GeoDataFrame with a declared CRS and a stable field ID.
descriptors = describe_polygons(fields)
```

For a dataset covering several UTM zones, partition it by an appropriate
projected CRS before measuring. See the [geometry workflow](docs/geometry-analysis.md)
for bounded dataset processing, regional summaries and descriptor associations.

The [2024 FTW descriptor pilot](docs/descriptor-pilot.md) and
[its research commands](research/geometry/README.md) use the same package. The
pilot scripts, configurations, tests and notes are outside the installed wheel.
Frozen inputs and outputs remain where the pilot recorded them.

See [Next steps](docs/next-steps.md) for the descriptor research, the
map-comparison study, and the route from a tested study to reusable instructions.

The initial import comes from
[`agroimpacts/ftw-baselines@ec441f1`](https://github.com/agroimpacts/ftw-baselines/tree/ec441f11b5a7b15c406fc6e5b964b3e9dec4000b)
and includes the local Zambia–Bahia comparison and guided review sources. See
the [original extraction notes](https://github.com/agroimpacts/ftw-baselines/blob/ec441f11b5a7b15c406fc6e5b964b3e9dec4000b/docs/geometry-extraction-and-reproduction.md)
for historical replay.
