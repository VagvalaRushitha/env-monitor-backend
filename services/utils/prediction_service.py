import numpy as np
from sklearn.linear_model import LinearRegression
from services.utils.db import environment_collection


def predict_aqi_multifeature(city):
    # Get last 50 records for better learning
    records = list(
        environment_collection
        .find({"city": city})
        .sort("timestamp", -1)
        .limit(50)
    )

    if len(records) < 10:
        return None  # Not enough data

    records = records[::-1]  # oldest → newest

    X = []
    y = []

    for r in records:
        pollutants = r.get("pollutants", {})

        if not pollutants:
            continue

        features = [
            pollutants.get("pm2_5", 0),
            pollutants.get("pm10", 0),
            pollutants.get("no2", 0),
            pollutants.get("so2", 0),
            pollutants.get("o3", 0),
            pollutants.get("co", 0) / 1000,  # µg → mg
            r.get("temperature", 0),
            r.get("humidity", 0),
        ]

        X.append(features)
        y.append(r["aqi"])

    if len(X) < 10:
        return None

    X = np.array(X)
    y = np.array(y)

    model = LinearRegression()
    model.fit(X, y)

    # Use latest record to predict next AQI
    latest = records[-1]
    p = latest["pollutants"]

    latest_features = np.array([[
        p.get("pm2_5", 0),
        p.get("pm10", 0),
        p.get("no2", 0),
        p.get("so2", 0),
        p.get("o3", 0),
        p.get("co", 0) / 1000,
        latest.get("temperature", 0),
        latest.get("humidity", 0),
    ]])

    prediction = model.predict(latest_features)[0]

    return round(float(prediction), 2)