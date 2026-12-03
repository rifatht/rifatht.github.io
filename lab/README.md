# RHT GeoScience Lab — 4.2.2

Two independent browser-based workspaces. Local files remain in browser memory. External street tiles and satellite catalogue/asset requests require Internet and disclose ordinary request metadata. AI-assisted software development.

## Map Studio
Import shapefile ZIP, matching SHP/DBF/PRJ components or KML. View point, line and polygon features over geographic basemaps, inspect attributes, draw and measure, buffer point features, and export KML or shapefile ZIP. EPSG:4326 and EPSG:3857 supported for vector inputs. Measurements are approximate. No polygon overlay or topology editing. See [Map Studio guide](map/guide.html).

## TerraSense Lab
Load true-colour satellite imagery or local single-band GeoTIFFs. Built-in and custom raster expressions, QA/NoData handling, polygon preview masks, selectable overlays, date comparison and sampled GeoTIFF exports. Live retrieval and compressed remote decoding are not independently verified. Preview-grid processing is not native-resolution raster algebra. Synthetic TIFFs are explicitly opt-in diagnostics only. See [TerraSense guide](terrasense/guide.html).

## Validation
Run `node lab/map/tests.cjs`, `node lab/terrasense/tests.cjs` and `node lab/terrasense/formula-tests.cjs` from the website root. Browser regression tests: `python lab/vector_browser_test.py` and `python lab/terrasense/scene_browser_test.py`. See [current validation](validation-current.txt). Computational tests establish implementation behaviour, not empirical research validity.
