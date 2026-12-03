# South Asia and Myanmar example
Source: the Natural Earth generalized world country shapefile already bundled with Map Studio (177 features). Public-domain Natural Earth data: https://www.naturalearthdata.com/about/terms-of-use/ . Eight selected countries (BGD, IND, NPL, BTN, PAK, LKA, AFG, MMR). The exact source vintage is not documented in the supplied kit; population and GDP estimates are historical, not current. No authoritative administrative boundaries or empirical study claims.

- `south_asia_boundaries.zip`: original country geometry and attributes, with ISO `id`, `weight` = population estimate, `value` = GDP estimate in millions multiplied by 1,000,000 divided by population estimate.
- `south_asia_points.zip`: one Shapely interior representative point per country, not a capital, facility, centroid or population-weighted location.
- Map Studio: select the regional example in its picker. Upload the ZIPs directly for independent import tests.
