from extensions import db
from datetime import datetime

class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)

    course_id = db.Column(db.Integer, nullable=False)
    course_title = db.Column(db.String(200))
    amount = db.Column(db.Integer)

    status = db.Column(db.String(50), default="pending")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)