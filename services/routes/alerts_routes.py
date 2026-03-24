from flask import Blueprint, jsonify, request
from bson import ObjectId
from datetime import datetime, timedelta
from services.utils.db import alerts_collection

alerts_bp = Blueprint("alerts", __name__)

# --------------------------------------------------
# AQI → LEVEL
# --------------------------------------------------
def aqi_level(aqi):
    if aqi <= 50:
        return "good"
    if aqi <= 100:
        return "moderate"
    if aqi <= 200:
        return "poor"
    if aqi <= 300:
        return "very_poor"
    return "severe"


# --------------------------------------------------
# INSERT ALERT (SAFE, NO DUPLICATES)
# --------------------------------------------------
def insert_alert_if_needed(city, aqi):
    level = aqi_level(aqi)

    recent = alerts_collection.find_one(
        {
            "city": city,
            "level": level
        },
        sort=[("timestamp", -1)]
    )

    # If same alert already exists → do nothing
    if recent:
        return

    alerts_collection.insert_one({
        "city": city,
        "aqi": aqi,
        "level": level,
        "message": f"{level.replace('_', ' ').title()} AQI detected in {city} ({aqi})",
        "isRead": False,
        "timestamp": datetime.utcnow()
    })


# --------------------------------------------------
# GET ALERTS (CITY-SPECIFIC)
# --------------------------------------------------
@alerts_bp.route("/alerts", methods=["GET"])
def get_alerts():
    city = request.args.get("city")

    query = {}
    if city:
        query["city"] = city

    alerts = []
    for alert in alerts_collection.find(query).sort("timestamp", -1):
        alert["_id"] = str(alert["_id"])
        alerts.append(alert)

    return jsonify(alerts)


# --------------------------------------------------
# MARK ALERT AS READ
# --------------------------------------------------
@alerts_bp.route("/alerts/<alert_id>/read", methods=["PUT"])
def mark_alert_read(alert_id):
    alerts_collection.update_one(
        {"_id": ObjectId(alert_id)},
        {"$set": {"isRead": True}}
    )
    return jsonify({"message": "Alert marked as read"})


# --------------------------------------------------
# DELETE ALERT
# --------------------------------------------------
@alerts_bp.route("/alerts/<alert_id>", methods=["DELETE"])
def delete_alert(alert_id):
    alerts_collection.delete_one({"_id": ObjectId(alert_id)})
    return jsonify({"message": "Alert deleted"})


# --------------------------------------------------
# UNREAD COUNT (CITY-SPECIFIC)
# --------------------------------------------------
@alerts_bp.route("/alerts/unread-count", methods=["GET"])
def unread_alert_count():
    city = request.args.get("city")

    query = {"isRead": False}
    if city:
        query["city"] = city

    count = alerts_collection.count_documents(query)
    return jsonify({"count": count})
