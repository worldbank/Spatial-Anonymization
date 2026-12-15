# Sample data (synthetic)

These files support the tutorials, the quickstart and the tests. **They contain
no survey data.** Every point in `zomba_synthetic_ea.csv` is a random draw.

| File | What it is |
| --- | --- |
| `zomba_synthetic_ea.csv` | 202 synthetic "enumeration area centroids" in Zomba, Malawi: 40 urban, 160 rural, plus 2 deliberately bad rows (swapped lat/lon, and a point outside the district) that show how the package logs dropped points. Columns: `ea_id`, `urban_rural`, `n_households` (random), `lon_ea_ctr`, `lat_ea_ctr`. |
| `zomba_admin3.geojson` | The 11 traditional authorities of Zomba district plus Zomba City (wards merged into one unit), simplified. WGS84. |
| `zomba_worldpop_2025_100m.tif` | WorldPop 2025 population counts per 100 m cell for the same area plus a 6 km margin. Public data. Used by the interactive demo as the density map and as the population source for the population-adaptive radius. Made with `scripts/make_sample_population.py`. |

## How the points were made

The points were drawn at random with probability proportional to WorldPop
population, so they fall where people live (not in Lake Chilwa or on Zomba
Plateau), then jittered within each 100 m pixel. They are not linked to any
household, survey or enumeration area. The script is
`scripts/make_sample_data.py` in the repository.

## Sources and licences

- Administrative boundaries: Malawi COD-AB, National Statistical Office of
  Malawi via OCHA, [CC BY-IGO](https://data.humdata.org/dataset/cod-ab-mwi).
  Modified: subset to Zomba, city wards merged, geometry simplified.
- Population weights: WorldPop (2025), constrained 100 m population counts,
  [CC BY 4.0](https://www.worldpop.org). Used to place the synthetic points, and
  shipped (clipped to the sample area) as `zomba_worldpop_2025_100m.tif`.
