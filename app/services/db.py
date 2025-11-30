from flask import current_app
from pymongo import MongoClient

def init_app(app):
    client = MongoClient(app.config['MONGO_URI'])
    app.mongo_client = client
    app.db = client.get_default_database()

def get_db():
    return current_app.db
