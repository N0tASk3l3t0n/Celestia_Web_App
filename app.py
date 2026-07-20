#Imports, Flask, ephem (Python import for planets), datetime (for time)
from flask import Flask, render_template, request
import requests
import ephem 
from datetime import datetime
app = Flask(__name__)

#NOMINATIM - City name → Coordinates 
def get_coordinates(city_name):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q":      city_name,
        "format": "json",
        "limit":  1
    }
    headers = {"User-Agent": "Celestia/1.0"}

    try:
        response = requests.get(url, params=params, headers=headers)
        date = response.json()

        if data:
            lat = data[0]["lat"]
            lng = data[0]["lon"]
            return lat, lng
        else:
            return None, None
    except Exception as e:
        print(f"Geocoding error: {e}")
        return None, None

        
