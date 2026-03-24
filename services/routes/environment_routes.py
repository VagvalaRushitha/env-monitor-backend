from flask import Blueprint, jsonify
from bson import ObjectId
from datetime import datetime

from config import CITIES
from services.utils.db import environment_collection
from services.utils.openweather_service import fetch_environment
from services.utils.prediction_service import predict_aqi_multifeature

# --------------------------------------------------
# DEFINE BLUEPRINT FIRST (VERY IMPORTANT)
# --------------------------------------------------
environment_bp = Blueprint("environment", __name__)

# --------------------------------------------------
# GET ENVIRONMENT DATA FOR A CITY
# URL: /api/environment/<city>
# --------------------------------------------------
@environment_bp.route("/environment/<city>", methods=["GET"])
def get_environment(city):
    data = fetch_environment(city)

    if not data:
        return jsonify({"error": "City not found"}), 404

    # Serialize MongoDB fields safely
    if "_id" in data:
        data["_id"] = str(data["_id"])

    if isinstance(data.get("timestamp"), datetime):
        data["timestamp"] = data["timestamp"].isoformat()

    return jsonify(data)


# --------------------------------------------------
# GET ALL CITIES (FOR MAP MARKERS)
# URL: /api/environment/cities
# --------------------------------------------------
@environment_bp.route("/environment/cities", methods=["GET"])
def get_cities():
    result = []

    for c in CITIES:
        record = list(
            environment_collection
            .find({"city": c["city"]})
            .sort("timestamp", -1)
            .limit(1)
        )

        aqi = record[0]["aqi"] if record else None

        result.append({
            "city": c["city"],
            "lat": c["lat"],
            "lng": c["lng"],
            "aqi": aqi
        })

    return jsonify(result)


# --------------------------------------------------
# CITY COMPARISON (SAME AQI AS DASHBOARD)
# URL: /api/environment/compare
# --------------------------------------------------
@environment_bp.route("/environment/compare", methods=["GET"])
def compare_cities():
    output = []

    for c in CITIES:
        record = list(
            environment_collection
            .find({"city": c["city"]})
            .sort("timestamp", -1)
            .limit(1)
        )

        if not record:
            continue

        output.append({
            "city": c["city"],
            "aqi": record[0]["aqi"]
        })

    return jsonify(output)


# --------------------------------------------------
# MULTI-FEATURE AQI PREDICTION
# URL: /api/environment/<city>/predict
# --------------------------------------------------
@environment_bp.route("/environment/<city>/predict", methods=["GET"])
def predict_aqi(city):
    predicted_value = predict_aqi_multifeature(city)

    if predicted_value is None:
        return jsonify({"error": "Not enough historical data"}), 400

    return jsonify({
        "city": city,
        "predicted_aqi": predicted_value
    })