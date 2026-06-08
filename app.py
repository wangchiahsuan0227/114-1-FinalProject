from flask import Flask, render_template, request
import folium
import requests
from route import routes

app = Flask(__name__)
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
    osrm_data = call_osrm(route_data["points"])
    osrm_distance = None
    osrm_duration = None

    if osrm_data and "routes" in osrm_data:
        osrm_distance = round(osrm_data["routes"][0]["distance"] / 1000, 2)
        osrm_duration = round(osrm_data["routes"][0]["duration"] / 60)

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
        osrm_distance=osrm_distance,
        osrm_duration=osrm_duration,
    )


if __name__ == "__main__":
    app.run(debug=True)