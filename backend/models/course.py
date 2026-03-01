from extensions import db

class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.String(300))
    price = db.Column(db.Integer)
    total_sessions = db.Column(db.Integer)
    sport = db.Column(db.String(50))
    level = db.Column(db.String(50))