# Ground-truth crop labels

The crop classifier trains on labelled points supplied here, one GeoJSON file
per region id (e.g. `bhakra.geojson`, matching `PRESET_REGIONS` in
`utils/constants.py`).

## Schema

A `FeatureCollection` of `Point` features. Each feature needs a `crop` property
whose value is one of the crop keys: `rice`, `wheat`, `cotton`, `others`.

```json
{
  "type": "FeatureCollection",
  "features": [
    { "type": "Feature",
      "geometry": { "type": "Point", "coordinates": [75.72, 29.84] },
      "properties": { "crop": "wheat" } }
  ]
}
```

## Important

`bhakra.geojson` here is a **small seed/template** so the pipeline runs
end-to-end. For the >85% accuracy target, replace or augment it with **real
ground-truth points** — e.g. from field surveys, India-WRIS, or published
NRSC/ISRO crop maps. Aim for a few hundred well-distributed points per class.
