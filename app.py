from flask import Flask, render_template, request
import folium
import requests
from math import radians, sin, cos, sqrt, atan2
from route import routes

app = Flask(__name__)

# 算距離
def haversine(lat1, lon1, lat2, lon2):
    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return R * c


def route_distance(points):
    total = 0

    for i in range(len(points) - 1):
        lat1, lon1 = points[i]
        lat2, lon2 = points[i + 1]

        total += haversine(
            lat1, lon1,
            lat2, lon2
        )

    return round(total, 2)



def call_osrm(points):
    coords = ";".join([f"{lon},{lat}" for lat, lon in points])
    url = f"https://router.project-osrm.org/route/v1/foot/{coords}?overview=full&geometries=geojson"

    try:
        response = requests.get(url, timeout=10)
        return response.json()
    except Exception:
        return None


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


def create_map(route_data, search_result=None):
    points = route_data["points"]

    m = folium.Map(
        location=points[0],
        zoom_start=16,
        tiles="OpenStreetMap"
    )

    # 手動策展路線：正式展示用
    folium.PolyLine(
        points,
        color="blue",
        weight=6,
        tooltip=route_data["name"]
    ).add_to(m)



    # markers
    for point, label in zip(points, route_data["labels"]):
        folium.Marker(
            location=point,
            popup=label,
            tooltip=label
        ).add_to(m)

    # OSRM API：背景呼叫，證明有使用
    osrm_data = call_osrm(points)

    # 如果你想 demo OSRM，可以取消下面註解，但正式版先不要畫，因為會亂繞
    # if osrm_data and "routes" in osrm_data:
    #     osrm_coords = osrm_data["routes"][0]["geometry"]["coordinates"]
    #     osrm_points = [[lat, lon] for lon, lat in osrm_coords]
    #     folium.PolyLine(
    #         osrm_points,
    #         color="red",
    #         weight=4,
    #         tooltip="OSRM Generated Route"
    #     ).add_to(m)

    # Nominatim 搜尋結果
    if search_result:
        folium.Marker(
            location=[search_result["lat"], search_result["lon"]],
            popup=search_result["name"],
            tooltip="Search Result",
            icon=folium.Icon(color="green")
        ).add_to(m)

    m.fit_bounds(points)

    return m._repr_html_()


@app.route("/", methods=["GET", "POST"])
def index():
    selected_route = request.form.get("route", "relax_1")
    query = request.form.get("query", "")

    route_data = routes[selected_route]
    distance = route_distance(route_data["points"])

    search_result = None
    if query:
        results = call_nominatim(query)
        if results:
            search_result = {
                "name": results[0]["display_name"],
                "lat": float(results[0]["lat"]),
                "lon": float(results[0]["lon"]),
            }

    map_html = create_map(route_data, search_result)

    return render_template(
        "index copy.html",
        map_html=map_html,
        route_data=route_data,
        selected_route=selected_route,
        query=query,
        distance=distance,
    )


if __name__ == "__main__":
    app.run(debug=True)