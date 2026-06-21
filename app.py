from flask import Flask, render_template, request
from route import routes
from position import POS_TYPES
from function import (
    build_recommendations,
    build_search_result,
    build_user_context,
    create_map,
    get_route_osrm_summary,
)

app = Flask(__name__)



@app.route("/", methods=["GET", "POST"])
def index():
    query = request.form.get("query", "")
    user_lat = request.form.get("user_lat", type=float)
    user_lon = request.form.get("user_lon", type=float)
    use_recommendation = request.form.get("use_recommendation") == "1"

    show_pois = request.form.getlist("poi_types")
    if not show_pois:
        show_pois = list(POS_TYPES.keys())

    sort_by = request.form.get("sort_by", "distance")
    top_3_routes = []
    distances_to_start = {}

    recommended_route = None
    recommend_distance = None
    if user_lat is not None and user_lon is not None and use_recommendation:
        recommendation = build_recommendations(routes, user_lat, user_lon, sort_by)
        recommended_route = recommendation["recommended_route"]
        recommend_distance = recommendation["recommend_distance"]
        top_3_routes = recommendation["top_3_routes"]
        distances_to_start = recommendation["distances_to_start"]

    selected_route = request.form.get("route")
    if use_recommendation and top_3_routes:
        selected_route = top_3_routes[0]
    elif not selected_route:
        selected_route = recommended_route or "relax_1"

    route_data = routes[selected_route]
    osrm_summary = get_route_osrm_summary(route_data)
    osrm_distance = osrm_summary["distance"]
    osrm_duration = osrm_summary["duration"]

    search_result = build_search_result(query)
    user_location, nearby_pois = build_user_context(user_lat, user_lon)

    map_html = create_map(
        route_data,
        search_result=search_result,
        user_location=user_location,
        show_pois=show_pois,
    )


    return render_template(
        "index copy.html",
        map_html=map_html,
        route_data=route_data,
        routes=routes,
        selected_route=selected_route,
        query=query,
        osrm_distance=osrm_distance,
        osrm_duration=osrm_duration,
        user_lat=user_lat,
        user_lon=user_lon,
        recommended_route=recommended_route,
        recommend_distance=recommend_distance,
        top_3_routes=top_3_routes,
        distances_to_start=distances_to_start,
        sort_by=sort_by,
        poi_types=POS_TYPES,
        show_pois=show_pois,
        nearby_pois=nearby_pois,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)