from pymongo import MongoClient
from app.config.settings import settings
import os


client = MongoClient(
    host = settings.MONGO_HOST,
    port = settings.MONGO_PORT
)

database = client[settings.MONGO_DB_NAME]

def collections(name: str):
    return database[name]

def close_mongodb_connection():
    client.close()   


# def collections(name: str):
#     host = os.getenv('MONGO_HOST', 'localhost')
#     port = int(os.getenv('MONGO_PORT', 27017))
#     dbname = os.getenv('MONGO_DB_NAME', 'cis')

#     url = f'mongodb://{host}:{port}/{dbname}'
#     client = MongoClient(url)
#     return client['cis'][name]
