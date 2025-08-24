from flask import request, jsonify
from models.syllabus_model import Syllabus
from bson import ObjectId
import gridfs
import traceback

def add_syllabus(db):
    print("Received request to add syllabus")
    data = request.form.to_dict()
    print("Data received:", data)

    try:
        required_fields = ['course_id', 'course_name', 'department_id', 'department_name', 'syllabus_name', 'created_by']
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")

        syllabus = {
            "course_id": data['course_id'],
            "course_name": data['course_name'],
            "department_id": data['department_id'],
            "department_name": data['department_name'],
            "syllabus_name": data['syllabus_name'],
            "created_by": data['created_by'],
        }

        if 'file' in request.files:
            fs = gridfs.GridFS(db)
            pdf_file = request.files['file']
            pdf_id = ObjectId()
            pdf_file.filename = f"{pdf_id}.pdf"
            fs.put(pdf_file, _id=pdf_id)
            syllabus['pdf_file_id'] = pdf_id
            print(f"Stored PDF with ID: {pdf_id}")

        result = db.syllabi.insert_one(syllabus)
        return jsonify({"message": "Syllabus added successfully!", "id": str(result.inserted_id)}), 201

    except Exception as e:
        print(f"Error occurred while adding syllabus: {e}")
        return jsonify({"error": "Failed to add syllabus", "details": str(e)}), 400

def get_syllabus(db):
    print("Received request to get syllabus")
    try:
        syllabi = list(db.syllabi.find())
        for syllabus in syllabi:
            syllabus['_id'] = str(syllabus['_id'])
            syllabus['pdf_file_id'] = str(syllabus['pdf_file_id'])
        return jsonify(syllabi), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Failed to fetch syllabi", "details": str(e)}), 500

def delete_syllabus(db, syllabus_id):
    print(f"Received request to delete syllabus with ID: {syllabus_id}")
    try:
        db.syllabi.delete_one({"_id": ObjectId(syllabus_id)})
        return jsonify({"message": "Syllabus deleted successfully!"}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Failed to delete syllabus", "details": str(e)}), 500

def view_syllabus(db, syllabus_id):
    print(f"Received request to view syllabus with ID: {syllabus_id}")
    try:
        fs = gridfs.GridFS(db)
        syllabus = db.syllabi.find_one({"_id": ObjectId(syllabus_id)})
        if syllabus and 'pdf_file_id' in syllabus:
            file_id = syllabus['pdf_file_id']
            pdf_file = fs.get(ObjectId(file_id))
            return pdf_file.read(), 200, {'Content-Type': 'application/pdf'}
        else:
            return jsonify({"error": "Syllabus not found or no PDF file associated"}), 404
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Failed to fetch syllabus PDF", "details": str(e)}), 500

def delete_syllabus(db, file_id):
    print("Received request to delete syllabus")
    try:
        # Convert the string ID to ObjectId
        syllabus_id = ObjectId(file_id)
        
        # Find the syllabus to get the associated pdf_file_id
        syllabus = db.syllabi.find_one({"_id": syllabus_id})
        if not syllabus:
            return jsonify({"error": "Syllabus not found."}), 404
        
        # Get the pdf_file_id from the syllabus
        pdf_file_id = syllabus.get("pdf_file_id")
        
        # Delete the syllabus from the database
        result = db.syllabi.delete_one({"_id": syllabus_id})
        
        if result.deleted_count == 1:
            # If there was a pdf_file_id, delete the corresponding PDF from GridFS
            if pdf_file_id:
                fs = gridfs.GridFS(db)  # Create a GridFS instance
                fs.delete(pdf_file_id)  # Delete the PDF file from GridFS
                print(f"Deleted PDF with ID: {pdf_file_id}")  # Log the deletion of the PDF
            
            return jsonify({"message": "Syllabus and associated PDF deleted successfully!"}), 200
        
        return jsonify({"error": "Syllabus not found."}), 404
    except Exception as e:
        print(f"Error occurred while deleting syllabus: {e}")
        return jsonify({"error": "Failed to delete syllabus", "details": str(e)}), 404
