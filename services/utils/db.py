from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

client = MongoClient("mongodb://localhost:27017/")
db = client[DB_NAME]

environment_collection = db["environment_data"]
alerts_collection = db["alerts"]
