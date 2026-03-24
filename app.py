from flask import Flask
from flask_cors import CORS

from threading import Thread
import time

from services.routes.environment_routes import environment_bp
from services.routes.health_routes import health_bp
from services.routes.history_routes import history_bp
from services.routes.alerts_routes import alerts_bp

from services.utils.openweather_service import fetch_environment
from config import CITIES

app = Flask(__name__)
CORS(app)

# --------------------------------------------------
# REGISTER ROUTES
# --------------------------------------------------
app.register_blueprint(health_bp)
app.register_blueprint(environment_bp, url_prefix="/api")
app.register_blueprint(history_bp, url_prefix="/api")
app.register_blueprint(alerts_bp, url_prefix="/api")


# --------------------------------------------------
# BACKGROUND DATA COLLECTOR (EVERY 60 SECONDS)
# --------------------------------------------------
def background_collector():
    print("🔁 Background collector started (60s interval)")
    while True:
        for c in CITIES:
            try:
                fetch_environment(c["city"])
            except Exception as e:
                print(f"Collector error for {c['city']}: {e}")
        time.sleep(60)


# --------------------------------------------------
# STARTUP PRELOAD (AVOID AQI = 0 ON MAP)
# --------------------------------------------------
def preload_default_city():
    try:
        print("📍 Preloading Hyderabad data...")
        fetch_environment("Hyderabad")
    except Exception as e:
        print("Preload failed:", e)


# --------------------------------------------------
# APP ENTRY POINT
# --------------------------------------------------
if __name__ == "__main__":

    # Preload default city so map never shows AQI = 0
    preload_default_city()

    # Start background collector thread
    Thread(target=background_collector, daemon=True).start()

    # Start Flask app
    app.run(debug=True, port=5000)
