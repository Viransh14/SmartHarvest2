"""GEE tile URL generation.

Rather than downloading rasters, we ask Earth Engine for an XYZ tile-URL
template via getMapId(). GEE renders the tiles server-side; the frontend's
Deck.gl / MapLibre consumes the template directly. This keeps the backend
stateless and avoids any local raster storage.
"""
from __future__ import annotations

import ee


def map_tile_url(image: "ee.Image", vis_params: dict) -> str:
    """Return an XYZ tile-URL template ({z}/{x}/{y}) for an ee.Image."""
    mapid = ee.Image(image).getMapId(vis_params)
    # earthengine-api returns a ready-to-use tile_fetcher with url_format.
    return mapid["tile_fetcher"].url_format
