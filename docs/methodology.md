# How it works

The package moves each survey point to a new, randomly chosen location nearby, so that the
published coordinates still say *roughly* where a cluster or household is (good enough to link
to rainfall, distance to roads or night lights) but not *exactly* where. The approach follows the
[DHS geographic displacement procedure](https://www.dhsprogram.com/pubs/pdf/SAR7/SAR7.pdf)
(Burgert et al., 2013) and the
[UNSD guidelines on spatial anonymization](https://unstats.un.org/unsd/statcom/52nd-session/documents/BG-3l-Spatial_Anonymization-E.pdf).

Every point goes through the same three steps.

## Before the steps: drop points outside the boundaries

Points that fall outside every admin unit you provide (usually GPS errors, such as swapped
latitude and longitude) are removed before displacement. They are listed in the run log and in
`intermediate_data/dropped_outside_boundary.csv`, so nothing disappears silently.

## Step 1. Select a radius

*How large should the uncertainty around this point be?*

With the **DHS preset** (`method="dhs"`), the maximum radius depends on the point's urban/rural
class:

| Class | Maximum displacement |
| --- | --- |
| Urban | 2 km |
| Rural | 5 km |
| A random 10% of rural points (`rural_extra_proportion=0.1`) | 10 km |
| Class unknown (no urban/rural column) | 5 km (`max_distance`) |

Rural areas get larger radii because they are sparsely populated: a 2 km circle in a village
contains far fewer people than a 2 km circle in a city, so it would give less protection. The
extra 10 km group makes it harder to assume that any rural point is within 5 km of its true
location. Exactly `round(rural_extra_proportion × number of rural points)` rural points are
chosen at random for that group. DHS uses 1% here; this package uses 10% on purpose (see
[Differences from the DHS procedure](#differences-from-the-dhs-procedure)). Pass
`rural_extra_proportion=0.01` to match DHS.

**Population threshold (experimental).** With `method="population_adaptive"` (set through an
`AnonymizationParams` object), the radius starts small and grows in steps until the area around
the point holds at least `min_population` people according to a population raster, up to the
maximum radius. This adapts the protection to local density, as the UNSD guidelines suggest, but
it is not yet validated for production use.

## Step 2. Displace the point

*Where inside that radius should the point go?*

The package draws a **random bearing** (0–360°) and a **random distance** up to the radius, then
computes the new location on the sphere (geodesic displacement, so distances are correct at any
latitude).

The distance is drawn so that the new point is equally likely to land anywhere in the circle:
`distance = radius × √u`, where `u` is uniform between 0 and 1. Points therefore move about
two thirds of the radius on average (1.3 km for urban points, 3.3 km for rural points at 5 km).

With the experimental population-threshold method, the point is moved to exactly the radius found
in step 1, at a random bearing.

## Step 3. Check constraints, retry if needed

*Is the new location acceptable?*

The candidate point must pass every active constraint:

- **Same admin unit** (`enforce_admin_boundary`, on in the DHS preset). The candidate must fall in
  the same admin unit as the *true* point, at the level you choose with `admin_level` and
  `admin_boundaries` (for example, traditional authority in Malawi). This keeps the published
  point consistent with the admin codes in the survey data.
- **Not in water** (`enforce_water_constraint`, off by default). Supply `water_boundaries`, or let
  the package download water bodies from OpenStreetMap.

If the candidate fails, the package draws a new bearing and distance and tries again, up to
`max_attempts` times. Points near a boundary of a small admin unit may need many attempts; this is
why the Malawi IHS6 run uses `max_attempts=5000`.

If a point still fails after `max_attempts`, it is **not** published: it is dropped from the
output and listed in the run log. With `relax_admin_constraint_on_failure=True`, the package
instead retries once more without the admin-unit constraint and flags the point with
`relaxed_admin=True`.

!!! note "Design principle"
    Population decides the *size* of the uncertainty region (step 1). Constraints only decide
    whether a candidate is *valid* (step 3); they never change the radius. Keeping the two apart
    avoids endless retry loops, keeps the run time predictable and makes each step testable on
    its own.

## Differences from the DHS procedure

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

## What displacement does and doesn't protect

Displacement protects against someone finding a respondent from the published coordinates
alone. It does not protect against linking through other variables: a village name, a
distinctive combination of survey answers or a rare facility nearby can still identify a
cluster. The UNSD guidelines recommend assessing disclosure risk after anonymization, and
reviewing every column you publish, not only the coordinates.

Keep these private:

- **The true coordinates** and the internal QA files that contain them (see
  [Outputs and privacy](outputs.md)).
- **The random seed**, if you set one. Anyone who has the seed and knows the method can
  regenerate the displacement.
- **Displacement distances.** The distance moved, together with the published point, places the
  true location on a circle; the public-release file leaves it out.
