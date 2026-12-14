---
title: "References"
---

## Methods

- Burgert, C. R., Colston, J., Roy, T., and Zachary, B. (2013).
  [*Geographic Displacement Procedure and Georeferenced Data Release Policy for the Demographic and Health Surveys*](https://www.dhsprogram.com/pubs/pdf/SAR7/SAR7.pdf).
  DHS Spatial Analysis Reports No. 7. ICF International. The displacement rules (2 km urban,
  5 km rural, 1% of rural clusters up to 10 km) and the admin-unit check come from here.
- Inter-Secretariat Working Group on Household Surveys (2021).
  [*Spatial Anonymization*](https://unstats.un.org/unsd/statcom/52nd-session/documents/BG-3l-Spatial_Anonymization-E.pdf).
  Guidance note, background document to the 52nd session of the UN Statistical Commission
  (item 3(l)). Prepared by the DHS Program (ICF) and the World Bank's Development Data Group;
  covers masking methods and how to measure disclosure risk.

## Data sources used by the package

- [geoBoundaries](https://www.geoboundaries.org/): open admin boundaries, downloaded
  automatically when you don't provide your own.
- [GADM](https://gadm.org/): fallback for admin boundaries. Check its licence before
  redistributing.
- [WorldPop](https://www.worldpop.org/): population rasters (CC BY 4.0) for population
  thresholds and population around displaced points.
- [OpenStreetMap](https://www.openstreetmap.org/copyright) via the Overpass API: water bodies
  (ODbL).

## Sample data

The synthetic sample in the package uses admin boundaries from the
[Malawi COD-AB](https://data.humdata.org/dataset/cod-ab-mwi) (National Statistical Office of
Malawi, via OCHA; CC BY-IGO) and population weights from WorldPop (CC BY 4.0). The points
themselves are random draws, not survey data.
