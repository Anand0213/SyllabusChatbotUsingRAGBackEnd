from pymongo import MongoClient

uri = 'mongodb+srv://anandluvrays407:6eWpIk7Vp6AZHTjB@syllabuschatbotcluster0.plxcc.mongodb.net/syllabusdb?retryWrites=true&w=majority&ssl=true&tls=true'
client = MongoClient(uri)

try:
    client.admin.command('ping')
    print("Connected to MongoDB successfully!")
except Exception as e:
    print("Error:", e)
