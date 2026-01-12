# map_by_fips_py

A Python-focused starter package for county-level univariate and bivariate choropleth maps.

## Install (editable)

```sh
pip install -e .
```

## Quick example

```python
import geopandas as gpd
import pandas as pd
from src.plot import map_by_fips, map_by_fips_bivariate

counties = gpd.read_file(
    "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_20m.zip"
)

values = pd.DataFrame({
    "GEOID": counties["GEOID"],
    "value": range(len(counties)),
    "other": range(len(counties))
})

ax = map_by_fips(counties, values, value_col="value")
ax.set_title("Univariate")

ax = map_by_fips_bivariate(counties, values, x_col="value", y_col="other")
ax.set_title("Bivariate")
```
