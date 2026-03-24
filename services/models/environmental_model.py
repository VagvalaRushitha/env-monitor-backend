from pymongo import MongoClient
from datetime import datetime
from config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["environment_data"]

def save_environment(data):
    data["timestamp"] = datetime.utcnow()
    return collection.insert_one(data)
