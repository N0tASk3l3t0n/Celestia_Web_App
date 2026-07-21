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


#Open Meteo - Coordinates → Weather  
def get_weather(lat, lng):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "current_weather": True,
        "hourly": "cloudcover"
    }

    try:
        response = requests.get(url, params=params)
        data = response.json()

        #Get current cloud cover from the first hourly entry
        cloud_cover = data["Hourly"]["cloudcover"][0]

        #Plain language rating based on cloud cover percentage
        if cloud_cover < 20:
            rating = "Excellent"
        elif cloud_cover < 50:
            rating = "Good"
        elif cloud_cover < 80:
            rating = "Poor"
        else:
            rating = "Unsuitable"
        
        return cloud_cover, rating
    
    except Exception as e:
        print(f"Weather error: {e}")
        return None, "Unavailable"


#EPHEM - Coordinates → Planet Positions
def get_planet_date(lat, lng, date=None, time=None):

    #Set up observer at users location
    observer = ephem.Observer()
    observer.lat = str(lat)
    observer.lon = str(lng)
    observer.elev = 0

    #Use provided Date/Time or fall back to now
    if date and time:
        observer.date = datetime.strptime(
            f"{date} {time}", "%Y-%m-%d %H:%M"
        )
    else:
        observer.date = datetime.utcnow()
    
    #All seven planets to track
   planets = [
    ephem.Mercury()
    ephem.Venus()
    ephem.Mars()
    ephem.Jupiter()
    ephem.Saturn()
    ephem.Uranus()
    ephem.Neptune()
   ]

   results = []

   for planet in planets:
    planet.compute(observer)

    #Convert from radians to degrees
    altitude = round(float(planet.alt) * (180 / 3.14159), 2)
    azimuth = round(float(planet.az) * (180 / 3.14159), 2)

    #Rise and Set times
    try:
        rise_time = observer.next_rising(planet).datetime().strftime("%H:%M")
        set_time = observer.next_setting(planet).datetime().strftime("%H:%M")
    except ephem.AlwaysUpError:
        rise_time = "Always up"
        set_time = "Always up"
    except ephem.NeverUpError:
        rise_time = "Never rises"
        set_time = "Never Sets"
    
    results.append({
        "name": planet.name,
        "altitude": altitude,
        "azimuth": azimuth,
        "is_visible": altitude > 0,
        "rise_time": rise_time,
        "set_time": set_time
    })

return results



#App Routes

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search", methods=[POST])
def search():
    city = request.form.get("city")
    lat = request.form.get("lat")
    lng = request.form.get("lng")
    date = request.form.get("date")
    time = request.form.get("time")

    #Step 1: Resolve Location
    #If city name is provided, geocode it via Nominatim
    if not lat or not lng:
        error = "Please enter a city name or coordinates."
        return render_template("index.html", error=error)
    #Step 2: get weather from Open-Meteo
    cloud_cover, rating = get_weather(lat, lng)

    #Step 3: Get planet positions using Ephem
    planets = get_planet_date(lat, lng, date, time)

    #Step 4: Send everything to the results page
    return render_template(
        "details.html",
        city=city or f"{lat}, {lng}",
        lat=lat,
        lng=lng,
        date=date,
        time=time,
        cloud_cover=cloud_cover,
        rating=rating,
        planets=planets
    )

    if __name__ == "__main__":
        app.run(debug=True)