from flask import jsonify, request
from models.user_model import UserModel
import bcrypt

def register_user(db):
    data = request.json
    if not data.get('email') or not data.get('username'):
        return jsonify({"error": "Email and username are required."}), 400

    if UserModel.find_by_email(db, data['email']):
        return jsonify({"error": "Email already exists."}), 400

    if UserModel.find_by_username(db, data['username']):
        return jsonify({"error": "Username already exists."}), 400

    hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
    data['password'] = hashed_password  # Store the hashed password

    UserModel.create_user(db, data)
    return jsonify({"message": "User registered successfully!"}), 201

def login_user(db):
    data = request.json
    identifier = data.get('identifier')
    password = data.get('password')

    if not identifier or not password:
        return jsonify({"error": "Identifier and password are required."}), 400

    user = UserModel.find_by_email(db, identifier) or UserModel.find_by_username(db, identifier)
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
        user_details = {
            "username": user['username'],
            "email": user['email'],
            "userType": user['userType'],
            "created_at": user['created_at']
        }
        return jsonify({"message": "User logged in successfully!", "user": user_details}), 200

    return jsonify({"error": "Invalid identifier or password."}), 401
