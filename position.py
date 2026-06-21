import math

POS_TYPES = {
    "toilet": {"label": "廁所", "color": "#CA8EFF", "icon_file": "廁所.png"},
    "convenience_store": {"label": "便利商店", "color": "#02C874", "icon_file": "便利商店.png"},
    "drinking_water": {"label": "飲水機", "color": "#b5e0ff", "icon_file": "水.png"},
    "bus_stop": {"label": "校巴站", "color": "#f50002", "icon_file": "巴士.png"},
    "dogs1": {"label": "校狗巧巧", "color": "#e9c893", "icon_file": "巧巧.png", "icon_size": 40, "image_size": 30},
    "dogs2": {"label": "校狗牛排", "color": "#ffffff", "icon_file": "steak.png", "icon_size": 40, "image_size": 30},


}

pos = [
    # 廁所
    {"type": "toilet", "name": "綜四廁所", "lat": 24.7957, "lon": 120.9967},
    {"type": "toilet", "name": "圖書館廁所", "lat": 24.7954, "lon": 120.9942},
    {"type": "toilet", "name": "小吃部廁所", "lat": 24.7928, "lon": 120.9930},
    {"type": "toilet", "name": "水木餐廳廁所", "lat": 24.7925, "lon": 120.9938},
    {"type": "toilet", "name": "風雲樓廁所", "lat": 24.7923, "lon": 120.9949},
    {"type": "toilet", "name": "台積館廁所", "lat": 24.7866, "lon": 120.9879},
    {"type": "toilet", "name": "體育館廁所", "lat": 24.7934, "lon": 120.9914},
    {"type": "toilet", "name": "蒙民偉樓廁所", "lat": 24.7935, "lon": 120.9920},
    # 便利商店
    {"type": "convenience_store", "name": "全家 清大金大店", "lat": 24.7955, "lon": 120.9966},
    {"type": "convenience_store", "name": "全家 清大新水木店", "lat": 24.7923, "lon": 120.9940},
    {"type": "convenience_store", "name": "711 清大門市", "lat": 24.7929, "lon": 120.9929},
    {"type": "convenience_store", "name": "711 清華竹師門市", "lat": 24.7855, "lon": 120.9909},
    # 飲水機
    {"type": "drinking_water", "name": "綜四飲水機", "lat": 24.7957, "lon": 120.9967},
    {"type": "drinking_water", "name": "圖書館飲水機", "lat": 24.7957, "lon": 120.9947},
    {"type": "drinking_water", "name": "小吃部飲水機", "lat": 24.7931, "lon": 120.9931},
    {"type": "drinking_water", "name": "體育館飲水機", "lat": 24.7934, "lon": 120.9917},
    {"type": "drinking_water", "name": "蒙民偉樓飲水機", "lat": 24.7934, "lon": 120.9919},
    {"type": "drinking_water", "name": "水木餐廳飲水機", "lat": 24.7923, "lon": 120.9938},
    {"type": "drinking_water", "name": "台積館飲水機", "lat": 24.7864, "lon": 120.9882},
    {"type": "drinking_water", "name": "教育學院飲水機", "lat": 24.7853, "lon": 120.9914},

    # 校巴站
    {"type": "bus_stop", "name": "校巴站｜北校門口", "lat": 24.7957, "lon": 120.9964},
    {"type": "bus_stop", "name": "校巴站｜綜二", "lat": 24.7939, "lon": 120.9936},
    {"type": "bus_stop", "name": "校巴站｜楓林小徑", "lat": 24.7917, "lon": 120.9923},
    {"type": "bus_stop", "name": "校巴站｜人社院", "lat": 24.7895, "lon": 120.9898},
    {"type": "bus_stop", "name": "校巴站｜台積館", "lat": 24.7869, "lon": 120.9884},
    {"type": "bus_stop", "name": "校巴站｜南門停車場", "lat": 24.7856, "lon": 120.9905},
    {"type": "bus_stop", "name": "校巴站｜奕園停車場", "lat": 24.7889, "lon": 120.9925},
    #校狗位置
    {"type": "dogs1", "name": "巧巧", "lat": 24.7929, "lon": 120.9934},
    {"type": "dogs2", "name": "牛排", "lat": 24.7931, "lon": 120.9934},
]


def haversine(lat1, lon1, lat2, lon2):
    """Return distance in meters between two coordinates."""
    r = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def route_distance_to_user(route_data, user_lat, user_lon):
    """Minimum distance from user to any waypoint on the route."""
    return min(
        haversine(user_lat, user_lon, lat, lon)
        for lat, lon in route_data["points"]
    )


def recommend_route(routes_dict, user_lat, user_lon):
    """Return the route key closest to the user's location."""
    best_key = None
    best_distance = float("inf")
    for key, route_data in routes_dict.items():
        distance = route_distance_to_user(route_data, user_lat, user_lon)
        if distance < best_distance:
            best_distance = distance
            best_key = key
    return best_key, round(best_distance)


def nearest_position(user_lat, user_lon, pos_type=None, limit=3):
    """Return nearest POSs, optionally filtered by type."""
    candidates = pos if pos_type is None else [p for p in pos if p["type"] == pos_type]
    ranked = sorted(
        candidates,
        key=lambda p: haversine(user_lat, user_lon, p["lat"], p["lon"]),
    )
    result = []
    for p in ranked[:limit]:
        distance = haversine(user_lat, user_lon, p["lat"], p["lon"])
        result.append({**p, "distance_m": round(distance)})
    return result