# Boundary data (public domain)

Files derived from **Natural Earth** 1:10m vector data (public domain, https://www.naturalearthdata.com/):

- `malawi_districts_ne10m.geojson`: the 28 districts of Malawi (Admin-1 states/provinces, v5.x).
  Natural Earth labels the Karonga polygon "Chitipa" by mistake; its GeoNames field (`gn_name`) reads
  "Karonga District" and it lies on the lake shore, so it is relabelled `Karonga`.
- `lake_malawi_ne10m.geojson`: Lake Malawi (physical/lakes).
- `neighbours_ne10m.geojson`: Malawi, Mozambique, Tanzania and Zambia outlines (simplified), for map context.

The four cities (Lilongwe, Blantyre, Mzuzu, Zomba) are not separate polygons; they are shown as points.
