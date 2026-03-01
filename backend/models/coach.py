from extensions import db

class Coach(db.Model):
    __tablename__ = "coaches"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    expertise = db.Column(db.String(255))
    status = db.Column(db.String(20), default="active")
    total_courses = db.Column(db.Integer, default=0)