from datetime import datetime
import bcrypt

class UserModel:
    @staticmethod
    def create_user(db, data):
        # Hash and insert the user data into MongoDB
        user = {
            "username": data['username'],
            "email": data['email'],
            "password": data['password'],  # Already hashed
            "userType": data.get('userType', 'student'),  # Default to 'student'
            "created_at": datetime.utcnow()
        }
        return db.users.insert_one(user)

    @staticmethod
    def find_by_email(db, email):
        return db.users.find_one({'email': email})

    @staticmethod
    def find_by_username(db, username):
        return db.users.find_one({'username': username})
