from flask import Blueprint, request, jsonify
from datetime import datetime
from services.utils.db import environment_collection

history_bp = Blueprint("history", __name__)

@history_bp.route("/history", methods=["GET"])
def get_history():
    city = request.args.get("city")
    start_date = request.args.get("from")
    end_date = request.args.get("to")
    sort_order = request.args.get("sort", "newest")

    query = {}

    # City filter
    if city and city != "All":
        query["city"] = city

    # Date filter
    if start_date or end_date:
        query["timestamp"] = {}

        if start_date:
            query["timestamp"]["$gte"] = datetime.fromisoformat(start_date)

        if end_date:
            query["timestamp"]["$lte"] = datetime.fromisoformat(end_date)

    # Sorting
    sort_value = -1 if sort_order == "newest" else 1

    records = (
        environment_collection
        .find(query)
        .sort("timestamp", sort_value)
    )

    result = []
    for doc in records:
        doc["_id"] = str(doc["_id"])
        result.append(doc)

    return jsonify(result)