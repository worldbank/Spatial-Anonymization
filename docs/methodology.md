---
title: "Overview"
---

![How a survey point is displaced. You set the radius policy, either fixed distances by
urban/rural class or a population-adaptive radius (step 1). The package then moves the point a
random distance and direction within that radius (step 2), and keeps it only if it stays in the
same admin unit and, if enabled, off water, drawing again otherwise
(step 3).](assets/displacement-steps.svg){fig-alt="Three-panel diagram: set the radius, displace the point within it, and check it stays in the same admin unit and off water, redrawing if not." width="100%"}

The package moves each survey point to a new, randomly chosen location nearby, so that the
published coordinates still say *roughly* where a cluster or household is (good enough to link
to rainfall, distance to roads or night lights) but not *exactly* where. The approach follows the
[DHS geographic displacement procedure](https://www.dhsprogram.com/pubs/pdf/SAR7/SAR7.pdf)
(Burgert et al., 2013) and the
[UNSD guidelines on spatial anonymization](https://unstats.un.org/unsd/statcom/52nd-session/documents/BG-3l-Spatial_Anonymization-E.pdf).

Every point goes through the same three steps.

## Step 0. Prepare coordinates

Before displacement, the package runs one basic check: every point must fall inside the admin
units you provide, or at least inside the national boundary (a point in a small gap between two
units is kept). Points that fail are usually GPS errors, such as swapped latitude and longitude or a
missing value recorded as 0, 0. They are removed, counted in the run log and listed in
`intermediate_data/dropped_outside_boundary.csv` in your output folder (without their coordinates
unless you set `save_true_coordinates=True`), so nothing disappears silently. Blank coordinates are
not dropped: the run stops and asks you to fix them first.

::: {.callout-important}
## This check does not clean your coordinates

A point can be inside the country and still be wrong. The package does not detect:

- points in the wrong place within the country, such as a household recorded in the wrong district
- device default or fallback locations shared by many households
- households far from the rest of their enumeration area
- duplicate or copied coordinates

Check and clean coordinates before running the package, for example by comparing each household
with the median location of its enumeration area. Displacement protects the locations you give it;
it does not correct them.
:::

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
[Comparison with the DHS procedure](#comparison-with-the-dhs-procedure)). Pass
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

::: {.callout-note title="Design principle"}
Population decides the *size* of the uncertainty region (step 1). Constraints only decide
whether a candidate is *valid* (step 3); they never change the radius. Keeping the two apart
avoids endless retry loops, keeps the run time predictable and makes each step testable on
its own.
:::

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

## Comparison with the DHS procedure

The techniques in this package build on the DHS displacement procedure (Burgert et al. 2013, DHS
Spatial Analysis Reports 7) and extend it.

| | DHS (SAR7) | This package (v0.1.0) |
| --- | --- | --- |
| Rural points moved up to 10 km | 1% of rural clusters | 10% by default (`rural_extra_proportion=0.1`); pass `0.01` to match DHS |
| Distance draw | Uniform between 0 and the radius, so points bunch near the true location | Uniform over the circle's area (`radius × √u`), so points move further on average (rural: about 3.5 km instead of 2.5 km at 5 km) |
| Admin constraint | Second-level admin unit | Any level you choose (`admin_level`) |
| Water | No check | Optional: redraw points that land in water (`enforce_water_constraint`) |
| Radius | Fixed by urban/rural class | Also a population-adaptive radius (experimental) |
