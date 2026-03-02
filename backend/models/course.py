from extensions import db

class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    time = db.Column(db.String(50))

    coach_id = db.Column(
        db.Integer,
        db.ForeignKey("coaches.id"),
        nullable=False
    )