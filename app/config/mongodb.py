from pymongo import MongoClient
import os

def collections(name: str):
    host = os.getenv('MONGO_HOST', 'localhost')
    port = int(os.getenv('MONGO_PORT', 27017))
    dbname = os.getenv('MONGO_DB_NAME', 'cis')

    url = f'mongodb://{host}:{port}/{dbname}'
    client = MongoClient(url)
    return client['cis'][name]
