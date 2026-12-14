---
title: "Comparison with DHS"
---

The package follows the DHS procedure (Burgert et al. 2013, DHS Spatial Analysis Reports 7) in
structure. It departs from it in two places **on purpose**, both to give respondents more
protection:

| | DHS (SAR7) | This package (v0.1.0) | Why |
| --- | --- | --- | --- |
| Rural points allowed up to 10 km | 1% ("every 100th" rural cluster) | **10%** (`rural_extra_proportion=0.1`) | With 1%, almost every rural point is known to be within 5 km. A larger share makes that assumption much weaker. |
| How the distance is drawn | Uniform between 0 and the radius ("random direction, random distance") | **Uniform over the area of the circle** (`radius × √u`) | DHS's draw piles points up near the true location: half of them move less than half the radius. Spreading points evenly over the circle means no part of it is more likely than another. |
| Admin check | Second-level admin unit | Any level you choose (`admin_level`) | Lets you match the admin codes published with your survey. |

What this means in practice: points move further on average than under DHS (urban about 1.3 km
instead of 1.0 km; rural about 3.5 km instead of 2.5 km at 5 km), so analyses that link
covariates to the published points get a little noisier.

To match DHS on the rural share, pass `rural_extra_proportion=0.01`:

```python
df_anon = anonymize_survey_coordinates(..., method="dhs", rural_extra_proportion=0.01)
```

The distance draw is not configurable in v0.1.0. `params.yaml` records the share used in each
run, and `diagnostics.displacement_statistics` checks the result against that share.
