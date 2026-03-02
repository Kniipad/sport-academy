from extensions import db

class ClassSession(db.Model):
    __tablename__ = "class_sessions"

    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, nullable=False)
    course_name = db.Column(db.String(100))
    date = db.Column(db.String(20))  # YYYY-MM-DD
    hourly_rate = db.Column(db.Integer)