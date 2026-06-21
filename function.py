import re
import folium
import requests
from flask import url_for
from position import POS_TYPES, haversine, nearest_position, pos, recommend_route


def call_osrm(points, overview="full", timeout=5):
    coords = ";".join([f"{lon},{lat}" for lat, lon in points])
    url = f"https://router.project-osrm.org/route/v1/foot/{coords}?overview={overview}&geometries=geojson"

    try:
        response = requests.get(url, timeout=timeout)
        return response.json()
    except Exception:
        return None


def parse_route_time(time_str):
    nums = re.findall(r"\d+", time_str)
    if not nums:
        return 999
    nums = [int(num) for num in nums]
    return sum(nums) / len(nums)


def osrm_distance_between(start_lat, start_lon, end_lat, end_lon):
    osrm_data = call_osrm([
        [start_lat, start_lon],
        [end_lat, end_lon],
    ], overview="false", timeout=2)
    if osrm_data and "routes" in osrm_data and osrm_data["routes"]:
        return osrm_data["routes"][0]["distance"]
    return None


def osrm_distances_from_user(user_lat, user_lon, destinations):
    coords = [f"{user_lon},{user_lat}"]
    coords.extend(f"{lon},{lat}" for lat, lon in destinations)
    destination_indexes = ";".join(str(index) for index in range(1, len(destinations) + 1))
    url = (
        f"https://router.project-osrm.org/table/v1/foot/{';'.join(coords)}"
        f"?sources=0&destinations={destination_indexes}&annotations=distance"
    )

    try:
        response = requests.get(url, timeout=3)
        data = response.json()
        if data.get("distances") and data["distances"][0]:
            return data["distances"][0]
    except Exception:
        pass

    return [None] * len(destinations)


def nearest_route_point(route_data, user_lat, user_lon):
    return min(
        route_data["points"],
        key=lambda point: haversine(user_lat, user_lon, point[0], point[1]),
    )


def call_nominatim(query):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "format": "json",
        "q": query,
        "limit": 5,
    }
    headers = {
        "User-Agent": "WanderNTHU student project"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        return response.json()
    except Exception:
        return []


def get_route_osrm_summary(route_data):
    osrm_data = call_osrm(route_data["points"])
    if osrm_data and "routes" in osrm_data:
        return {
            "distance": round(osrm_data["routes"][0]["distance"] / 1000, 2),
            "duration": round(osrm_data["routes"][0]["duration"] / 45),
        }
    return {
        "distance": None,
        "duration": None,
    }


def build_recommendations(routes, user_lat, user_lon, sort_by):
    recommended_route, recommend_distance = recommend_route(routes, user_lat, user_lon)
    distances_to_start = {}
    route_nearest_points = {}

    for route_key, route_info in routes.items():
        route_nearest_points[route_key] = nearest_route_point(route_info, user_lat, user_lon)

    route_keys = list(routes.keys())
    osrm_distances = osrm_distances_from_user(
        user_lat,
        user_lon,
        [route_nearest_points[route_key] for route_key in route_keys],
    )

    for route_key, osrm_distance in zip(route_keys, osrm_distances):
        nearest_lat, nearest_lon = route_nearest_points[route_key]
        distances_to_start[route_key] = (
            osrm_distance
            if osrm_distance is not None
            else haversine(user_lat, user_lon, nearest_lat, nearest_lon)
        )

    if sort_by == "time":
        sorted_route_keys = sorted(
            routes.keys(),
            key=lambda key: parse_route_time(routes[key]["time"]),
        )
    else:
        sorted_route_keys = sorted(
            routes.keys(),
            key=lambda key: distances_to_start[key],
        )

    return {
        "recommended_route": recommended_route,
        "recommend_distance": recommend_distance,
        "top_3_routes": sorted_route_keys[:3],
        "distances_to_start": distances_to_start,
    }


def build_search_result(query):
    if not query:
        return None

    results = call_nominatim(query)
    if not results:
        return None

    return {
        "name": results[0]["display_name"],
        "lat": float(results[0]["lat"]),
        "lon": float(results[0]["lon"]),
    }


def build_user_context(user_lat, user_lon):
    if user_lat is None or user_lon is None:
        return None, {}

    user_location = {"lat": user_lat, "lon": user_lon}
    nearby_pois = {}
    for poi_type in POS_TYPES:
        nearby = nearest_position(user_lat, user_lon, pos_type=poi_type, limit=1)
        if nearby:
            nearby_pois[poi_type] = nearby[0]

    return user_location, nearby_pois


def make_poi_icon(meta):
    icon_file = meta.get("icon_file")
    if not icon_file:
        return None
    icon_url = url_for("static", filename=f"icons/{icon_file}", _external=True)
    icon_color = meta.get("color", "#7b1fa2")
    icon_size = meta.get("icon_size", 32)
    image_size = meta.get("image_size", 20)
    icon_anchor = icon_size // 2
    return folium.DivIcon(
        html=f"""
        <div style="
            width: {icon_size}px;
            height: {icon_size}px;
            border-radius: 50%;
            background: {icon_color};
            display: flex;
            align-items: center;
            justify-content: center;
            border: 2px solid white;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
        ">
            <img src="{icon_url}" style="width: {image_size}px; height: {image_size}px; object-fit: contain;">
        </div>
        """,
        icon_size=(icon_size, icon_size),
        icon_anchor=(icon_anchor, icon_anchor),
        popup_anchor=(0, -icon_anchor),
    )


def create_map(route_data, search_result=None, user_location=None, show_pois=None):
    points = route_data["points"]

    m = folium.Map(
        location=points[0],
        zoom_start=16,
        tiles="OpenStreetMap",
    )

    folium.PolyLine(
        points,
        color="blue",
        weight=6,
        tooltip=route_data["name"],
    ).add_to(m)

    for point, label in zip(points, route_data["labels"]):
        folium.Marker(
            location=point,
            popup=label,
            tooltip=label,
        ).add_to(m)

    access_points = []

    if user_location:
        folium.Marker(
            location=[user_location["lat"], user_location["lon"]],
            popup="你的位置",
            tooltip="你的位置",
            icon=folium.Icon(color="green", icon="user"),
        ).add_to(m)

        route_nearest_lat, route_nearest_lon = nearest_route_point(
            route_data,
            user_location["lat"],
            user_location["lon"],
        )
        access_osrm = call_osrm([
            [user_location["lat"], user_location["lon"]],
            [route_nearest_lat, route_nearest_lon],
        ])

        if access_osrm and "routes" in access_osrm and access_osrm["routes"]:
            osrm_coords = access_osrm["routes"][0]["geometry"]["coordinates"]
            access_points = [[lat, lon] for lon, lat in osrm_coords]
        else:
            access_points = [
                [user_location["lat"], user_location["lon"]],
                [route_nearest_lat, route_nearest_lon],
            ]

        folium.PolyLine(
            access_points,
            color="orange",
            weight=5,
            dash_array="8, 8",
            tooltip="你的位置到路線最近點",
        ).add_to(m)

        folium.Marker(
            location=[route_nearest_lat, route_nearest_lon],
            popup="路線最近點",
            tooltip="路線最近點",
            icon=folium.Icon(color="orange", icon="flag"),
        ).add_to(m)

    if search_result:
        folium.Marker(
            location=[search_result["lat"], search_result["lon"]],
            popup=search_result["name"],
            tooltip="Search Result",
            icon=folium.Icon(color="green"),
        ).add_to(m)

    if show_pois is None:
        show_pois = list(POS_TYPES.keys())

    for poi_type in show_pois:
        if poi_type not in POS_TYPES:
            continue
        meta = POS_TYPES[poi_type]
        group = folium.FeatureGroup(name=meta["label"], show=True)
        for poi in pos:
            if poi["type"] != poi_type:
                continue
            icon = make_poi_icon(meta)
            if icon:
                folium.Marker(
                    location=[poi["lat"], poi["lon"]],
                    popup=poi["name"],
                    tooltip=poi["name"],
                    icon=icon,
                ).add_to(group)
            else:
                folium.CircleMarker(
                    location=[poi["lat"], poi["lon"]],
                    radius=8,
                    color=meta["color"],
                    fill=True,
                    fill_color=meta["color"],
                    fill_opacity=0.9,
                    popup=poi["name"],
                    tooltip=poi["name"],
                ).add_to(group)
        group.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    all_points = list(points)
    if user_location:
        all_points.append([user_location["lat"], user_location["lon"]])
        all_points.extend(access_points)
    m.fit_bounds(all_points)

    return m._repr_html_()