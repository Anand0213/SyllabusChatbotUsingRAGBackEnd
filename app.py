from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
from controllers import syllabus_controller, user_controller, pdf_chat_controller

# Initialize the Flask app
app = Flask(__name__)
CORS(app)

# MongoDB URI configuration
app.config['MONGO_URI'] = 'mongodb+srv://anandluvrays407:6eWpIk7Vp6AZHTjB@syllabuschatbotcluster0.plxcc.mongodb.net/syllabusdb?retryWrites=true&w=majority&ssl=true'
client = MongoClient(app.config['MONGO_URI'])  # Create a MongoDB client
db = client.get_default_database()  # Get the default database

# Register syllabus routes
@app.route('/add_syllabus', methods=['POST'])
def add_syllabus():
    return syllabus_controller.add_syllabus(db)

@app.route('/get_syllabus', methods=['GET'])
def get_syllabus():
    return syllabus_controller.get_syllabus(db)

@app.route('/view_syllabus/pdf/<file_id>', methods=['GET'])
def view_syllabus(file_id):
    return syllabus_controller.view_syllabus(db, file_id)

@app.route('/delete_syllabus/<file_id>', methods=['DELETE'])
def delete_syllabus(file_id):
    return syllabus_controller.delete_syllabus(db, file_id)

# Register user routes
@app.route('/register_user', methods=['POST'])
def register_user():
    return user_controller.register_user(db)

@app.route('/login_user', methods=['POST'])
def login_user():
    return user_controller.login_user(db)

from controllers import pdf_chat_controller  # Import the new controller

# Add the new endpoint for chatting with PDF
@app.route('/chat_with_pdf', methods=['POST'])
def chat_with_pdf():
    return pdf_chat_controller.chat_with_pdf(db)


# Run the Flask app
if __name__ == '__main__':
    app.run(debug=False)
