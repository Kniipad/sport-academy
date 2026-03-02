from extensions import db

class Coach(db.Model):
    __tablename__ = "coaches"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

    courses = db.relationship("Course", backref="coach")