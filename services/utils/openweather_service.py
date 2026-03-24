import requests
from datetime import datetime, timedelta

from config import (
    OPENWEATHER_API_KEY,
    WEATHER_URL,
    AIR_URL,
    CITIES
)

from services.utils.db import (
    environment_collection,
    alerts_collection
)

# ==================================================
# CPCB AQI SUB-INDEX FUNCTIONS (INDIA)
# ==================================================

def sub_pm25(v):
    return 50 if v <= 30 else 100 if v <= 60 else 200 if v <= 90 else 300 if v <= 120 else 400

def sub_pm10(v):
    return 50 if v <= 50 else 100 if v <= 100 else 200 if v <= 250 else 300 if v <= 350 else 400

def sub_no2(v):
    return 50 if v <= 40 else 100 if v <= 80 else 200 if v <= 180 else 300 if v <= 280 else 400

def sub_so2(v):
    return 50 if v <= 40 else 100 if v <= 80 else 200 if v <= 380 else 300 if v <= 800 else 400

def sub_o3(v):
    return 50 if v <= 50 else 100 if v <= 100 else 200 if v <= 168 else 300 if v <= 208 else 400

def sub_co(v):
    return 50 if v <= 1 else 100 if v <= 2 else 200 if v <= 10 else 300 if v <= 17 else 400


def calculate_aqi(components):
    return max([
        sub_pm25(components["pm2_5"]),
        sub_pm10(components["pm10"]),
        sub_no2(components["no2"]),
        sub_so2(components["so2"]),
        sub_o3(components["o3"]),
        sub_co(components["co"] / 1000),  # µg → mg
    ])


# ==================================================
# CITY CALIBRATION (REALISTIC INDIA)
# ==================================================

CITY_MULTIPLIER = {
    "Delhi": 1.45,
    "Kolkata": 1.25,
    "Mumbai": 1.10,
    "Pune": 1.15,
    "Chennai": 1.05,
    "Hyderabad": 1.05,
    "Bangalore": 0.95,
    "Ahmedabad": 1.10,
}

def calibrate_city(city, aqi):
    return min(int(aqi * CITY_MULTIPLIER.get(city, 1.0)), 500)


# ==================================================
# ALERT HELPERS (NO DUPLICATES)
# ==================================================

def aqi_level(aqi):
    if aqi <= 50: return "good"
    if aqi <= 100: return "moderate"
    if aqi <= 200: return "poor"
    if aqi <= 300: return "very_poor"
    return "severe"


def insert_alert_if_needed(city, aqi):
    level = aqi_level(aqi)

    exists = alerts_collection.find_one({
        "city": city,
        "level": level
    })

    if exists:
        return

    alerts_collection.insert_one({
        "city": city,
        "aqi": aqi,
        "level": level,
        "message": f"{level.replace('_', ' ').title()} AQI detected in {city} ({aqi})",
        "isRead": False,
        "timestamp": datetime.utcnow()
    })


# ==================================================
# MAIN FETCH FUNCTION
# ==================================================

def fetch_environment(city):

    # ---------- FAST CACHE (60s) ----------
    cached = environment_collection.find_one(
        {"city": city},
        sort=[("timestamp", -1)]
    )

    if cached and datetime.utcnow() - cached["timestamp"] < timedelta(seconds=60):
        cached["_id"] = str(cached["_id"])
        cached["trends"] = build_trends(city)
        return cached

    # ---------- CITY LOOKUP ----------
    city_info = next((c for c in CITIES if c["city"] == city), None)
    if not city_info:
        return None

    lat, lon = city_info["lat"], city_info["lng"]

    # ---------- API CALLS ----------
    weather = requests.get(
        WEATHER_URL,
        params={"lat": lat, "lon": lon, "units": "metric", "appid": OPENWEATHER_API_KEY},
        timeout=5
    ).json()

    air = requests.get(
        AIR_URL,
        params={"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY},
        timeout=5
    ).json()

    components = air["list"][0]["components"]

    base_aqi = calculate_aqi(components)
    final_aqi = calibrate_city(city, base_aqi)

    data = {
        "city": city,
        "aqi": final_aqi,
        "temperature": weather["main"]["temp"],
        "humidity": weather["main"]["humidity"],
        "wind": weather["wind"]["speed"],
        "pressure": weather["main"]["pressure"],
        "visibility": weather.get("visibility", 0) / 1000,
        "pollutants": components,
        "timestamp": datetime.utcnow()
    }

    environment_collection.insert_one(data)

    # ---------- ALERT (ONCE PER LEVEL) ----------
    if final_aqi > 100:
        insert_alert_if_needed(city, final_aqi)

    data["trends"] = build_trends(city)
    return data


# ==================================================
# TREND BUILDER
# ==================================================

def build_trends(city):
    records = list(
        environment_collection
        .find({"city": city})
        .sort("timestamp", -1)
        .limit(6)
    )

    # Reverse to oldest → newest
    records = records[::-1]

    def pad(values):
        if not values:
            return [0, 0, 0, 0, 0, 0]
        while len(values) < 6:
            values.insert(0, values[0])
        return values

    return {
        "aqi": pad([r["aqi"] for r in records]),
        "temperature": pad([r["temperature"] for r in records]),
        "humidity": pad([r["humidity"] for r in records]),
    }

