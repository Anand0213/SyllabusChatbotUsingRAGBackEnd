from flask_mongoengine import MongoEngine
from datetime import datetime

db = MongoEngine()

class Syllabus(db.Document):
    course_id = db.StringField(required=True)
    course_name = db.StringField(required=True)
    department_id = db.StringField(required=True)
    department_name = db.StringField(required=True)
    syllabus_name = db.StringField(required=True)
    created_by = db.StringField(required=True)
    created_at = db.DateTimeField(default=datetime.utcnow)
    updated_at = db.DateTimeField(default=datetime.utcnow)
    pdf_file = db.FileField()  # To store PDF files

    def save(self, *args, **kwargs):
        self.updated_at = datetime.utcnow()  # Update timestamp on save
        super(Syllabus, self).save(*args, **kwargs)

    @classmethod
    def get_pdf(cls, syllabus_id):
        """ Retrieve the PDF file by syllabus ID """
        syllabus = cls.objects(id=syllabus_id).first()
        if syllabus and syllabus.pdf_file:
            return syllabus.pdf_file.read()  # Returns the PDF data
        return None
