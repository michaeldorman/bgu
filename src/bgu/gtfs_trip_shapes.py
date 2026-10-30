#!/usr/bin/python3
def gtfs_trip_shapes(gtfs_path: str, output_path: str='trip_shapes.gpkg'):
    """
    Create line layer of trip shapes with calendar
    """
    import pandas as pd
    import geopandas as gpd
    import shapely
    # Read
    print('reading:', gtfs_path)
    agency = pd.read_csv(gtfs_path + 'agency.txt')
    routes = pd.read_csv(gtfs_path + 'routes.txt')
    trips = pd.read_csv(gtfs_path + 'trips.txt')
    shapes = pd.read_csv(gtfs_path + 'shapes.txt')
    calendar = pd.read_csv(gtfs_path + 'calendar.txt')
    # Subset
    routes = routes[['route_id', 'route_short_name', 'agency_id']]
    agency = agency[['agency_id', 'agency_name']]
    # Merge
    routes = pd.merge(routes, agency, on='agency_id', how='left')
    trips = pd.merge(trips, routes[['route_id', 'route_short_name', 'agency_name']], on='route_id', how='left')
    # Shapes to points
    shapes = shapes.sort_values(['shape_id', 'shape_pt_sequence'])
    geom = gpd.points_from_xy(shapes['shape_pt_lon'], shapes['shape_pt_lat'])
    shapes = gpd.GeoDataFrame(shapes, geometry=geom)
    # Points to lines
    shapes = shapes.groupby(['shape_id']).agg({
        'geometry': lambda x: shapely.geometry.LineString(x.to_list())
    }).reset_index()
    # Merge trips with shapes
    trips = pd.merge(trips, shapes, on='shape_id', how='left')
    # Calculate weekly frequency
    # calendar = calendar.drop(['start_date', 'end_date'], axis=1)
    trips = pd.merge(trips, calendar, on='service_id', how='left')
    # To 'GeoDataFrame'
    trips = gpd.GeoDataFrame(trips, crs=4326)
    # Check
    print('geometry types count:', trips.geom_type.value_counts())
    # Subset columns
    trips = trips.drop(columns='route_id')
    trips = trips.drop(columns='trip_headsign')
    trips = trips.drop(columns='direction_id')
    # Write
    print('writing:', output_path)
    trips.to_file(output_path, encoding='utf-8')


