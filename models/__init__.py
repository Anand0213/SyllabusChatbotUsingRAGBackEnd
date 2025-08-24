from flask_pymongo import PyMongo

# Initialize the PyMongo object
mongo = PyMongo()

def init_mongo(app):
    global mongo
    mongo.init_app(app)  # Initialize with the Flask app
