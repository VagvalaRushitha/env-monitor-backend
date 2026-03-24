import os

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
AIR_URL = "https://api.openweathermap.org/data/2.5/air_pollution"

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "ecosense"

CITIES = [
    {"city": "Delhi", "lat": 28.6139, "lng": 77.2090},
    {"city": "Mumbai", "lat": 19.0760, "lng": 72.8777},
    {"city": "Bangalore", "lat": 12.9716, "lng": 77.5946},
    {"city": "Chennai", "lat": 13.0827, "lng": 80.2707},
    {"city": "Hyderabad", "lat": 17.3850, "lng": 78.4867},
    {"city": "Kolkata", "lat": 22.5726, "lng": 88.3639},
    {"city": "Pune", "lat": 18.5204, "lng": 73.8567},
    {"city": "Ahmedabad", "lat": 23.0225, "lng": 72.5714},
    {"city": "Jaipur", "lat": 26.9124, "lng": 75.7873},
    {"city": "Chandigarh", "lat": 30.7333, "lng": 76.7794},
    {"city": "Lucknow", "lat": 26.8467, "lng": 80.9462},
    {"city": "Bhopal", "lat": 23.2599, "lng": 77.4126},
    {"city": "Indore", "lat": 22.7196, "lng": 75.8577},
    {"city": "Patna", "lat": 25.5941, "lng": 85.1376},
    {"city": "Ranchi", "lat": 23.3441, "lng": 85.3096},
    {"city": "Bhubaneswar", "lat": 20.2961, "lng": 85.8245},
    {"city": "Guwahati", "lat": 26.1445, "lng": 91.7362},
    {"city": "Shillong", "lat": 25.5788, "lng": 91.8933},
    {"city": "Imphal", "lat": 24.8170, "lng": 93.9368},
    {"city": "Agartala", "lat": 23.8315, "lng": 91.2868},
    {"city": "Aizawl", "lat": 23.7271, "lng": 92.7176},
    {"city": "Kohima", "lat": 25.6747, "lng": 94.1086},
    {"city": "Itanagar", "lat": 27.0844, "lng": 93.6053},
    {"city": "Gangtok", "lat": 27.3314, "lng": 88.6138},
    {"city": "Dehradun", "lat": 30.3165, "lng": 78.0322},
    {"city": "Shimla", "lat": 31.1048, "lng": 77.1734},
    {"city": "Srinagar", "lat": 34.0837, "lng": 74.7973},
    {"city": "Jammu", "lat": 32.7266, "lng": 74.8570}
]
