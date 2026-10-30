#!/usr/bin/python3
def raster_to_polygons(src, band: int=1):
    """
    read polygons from rasterio file connection, as GeoDataFrame, for specific raster band.
    """
    import numpy as np
    import shapely
    import geopandas as gpd
    import rasterio
    import rasterio.mask
    # Read
    r = src.read(band)
    # To polygons
    shapes = rasterio.features.shapes(r, transform=src.transform)
    geoms = []
    values = []
    for geom,val in shapes:
        geoms.append(shapely.geometry.shape(geom))
        values.append(val)
    result = gpd.GeoDataFrame({'value': values, 'geometry': geoms}, crs=src.crs)
    if src.nodata is not None:
        result.loc[result['value'] == src.nodata, 'value'] = np.nan
    return result
