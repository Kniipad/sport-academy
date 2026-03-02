from extensions import db

class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)

    # ข้อมูลพื้นฐาน
    title = db.Column(db.String(100), nullable=False)
    sport = db.Column(db.String(50))       # ฟุตบอล / ว่ายน้ำ ฯลฯ
    level = db.Column(db.String(50))       # Beginner / Intermediate
    description = db.Column(db.Text)

    # เวลาเรียน
    time = db.Column(db.String(50))        # จันทร์ 17:00-19:00
    max_students = db.Column(db.Integer)

    # ความสัมพันธ์
    coach_id = db.Column(
        db.Integer,
        db.ForeignKey("coaches.id"),
        nullable=False
    )

    # ความสัมพันธ์กับนักเรียน (ผ่าน enrollment table)
    students = db.relationship("Enrollment", back_populates="course")