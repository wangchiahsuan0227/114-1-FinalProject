# WanderNTHU 🚶‍♂️

WanderNTHU is an interactive campus walking guide designed for National Tsing Hua University (NTHU). The system helps users explore different walking routes, discover points of interest, and receive route recommendations based on their location and walking purpose.

## Features

### 🗺 Interactive Route Visualization

* Display walking routes on an interactive OpenStreetMap-based map.
* Different routes are visualized with route lines and markers.
* Route information includes:

  * Distance
  * Estimated walking time
  * Route description
  * Steepness indicator

### 📍 Current Location Detection

* Users can obtain their current location through browser geolocation.
* The system automatically records the user's coordinates.
* Nearby routes and facilities can be recommended based on the detected location.

### ✨ Route Recommendation System

* Users select a walking purpose, such as:

  * Relaxation
  * Exercise
  * Scenic Exploration
* The system considers the user's current location and recommends the most suitable route.
* Recommendations are ranked according to route relevance and proximity.

### 🔎 Place Search

* Search locations within or around the NTHU campus.
* Geocoding is performed through the Nominatim API.
* Search results are displayed directly on the map.

### 🏫 Points of Interest (POI)

Users can display and filter different campus facilities, including:

* Convenience stores
* Water dispensers
* Bus stops
* Restrooms
* Restaurants and food locations

Custom icons are used to improve map readability.

## Data Sources

### OpenStreetMap (OSM)

OpenStreetMap provides the base map and geographic data.

### Nominatim API

Used for geocoding and location search.

### OSRM API

Used for route distance estimation, travel time calculation, and route geometry generation.

## Technologies Used

### Backend

* Python
* Flask

### Frontend

* HTML
* CSS
* JavaScript

### Mapping Libraries

* Folium
* OpenStreetMap

### APIs

* Nominatim API
* OSRM API

## Project Structure

```text
Final_Project/
│
├── app.py
├── route.py
├── position.py
├── function.py
│
├── templates/
│   └── index copy.html
│
├── static/
│   └── icons/
│
└── cache/
```

## How to Run

1. Clone the repository.

```bash
git clone <repository-url>
```

2. Install dependencies.

```bash
pip install flask folium requests
```

3. Run the application.

```bash
python app.py
```

4. Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Future Improvements

* More personalized route recommendations
* Route rating and feedback system
* Multi-stop route planning
* Mobile-friendly interface
* Route sharing functionality

## Authors

NTHU Programming Final Project Team

WanderNTHU – Explore NTHU in a smarter and more enjoyable way.

