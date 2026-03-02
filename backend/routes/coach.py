from flask import Blueprint, jsonify, request
from extensions import db
from models.class_session import ClassSession

from models.course import Course
from models.attendance import Attendance
# ===============================
# COACH ROUTES
# ===============================
from models.attendance import Attendance
from datetime import datetime

coach_bp = Blueprint("coach", __name__, url_prefix="/coach")

@coach_bp.route("/", methods=["GET"], strict_slashes=False)
def coach_dashboard():
    coach_id = request.args.get("coach_id")
    
    # ถ้าไม่มี coach_id ให้คืนค่าว่างเปล่าแทนที่จะ Error 400
    if not coach_id:
        return jsonify({
            "todayClasses": [],
            "teachingCourses": [],
            "notifications": 0
        }), 200

    # In a real app, query Today's classes for this coach
    sessions = ClassSession.query.filter_by(coach_id=coach_id).all()

    today_classes = [
        {
            "id": s.id,
            "time": "TBD",
            "course": s.course_name,
            "group": "General",
            "taughtSessions": 0,
            "incomePerSession": s.hourly_rate or 0,
        }
        for s in sessions
    ]

    return jsonify({
        "todayClasses": today_classes
    }), 200
    

@coach_bp.route("/attendance", methods=["POST"])
def coach_attendance():
    data = request.json
    student_id = data.get("student_id")
    course_id = data.get("course_id")

    if not student_id or not course_id:
        return {"error": "Missing data"}, 400

    student = Student.query.get(student_id)

    if not student:
        return {"error": "Student not found"}, 404

    if student.credits <= 0:
        return {"error": "No credits left"}, 400

    # 1️⃣ บันทึก attendance
    attendance = Attendance(
        student_id=student_id,
        course_id=course_id,
        status="present"
    )

    # 2️⃣ ลดเครดิต
    student.credits -= 1

    # 3️⃣ สร้าง notification
    notification = Notification(
        student_id=student_id,
        type="class",
        title="Attendance Recorded",
        message="You attended today's class",
    )

    db.session.add(attendance)
    db.session.add(notification)
    db.session.commit()

    return {"message": "Check-in success"}, 201

# =========================
# GET: ตารางสอนของโค้ช
# =========================
@coach_bp.route("/schedule", methods=["GET"])
def get_schedule():
    coach_id = request.args.get("coach_id")
    date = request.args.get("date")

    if not coach_id:
        return jsonify([]), 200

    query = ClassSession.query.filter_by(coach_id=coach_id)
    if date:
        query = query.filter_by(date=date)

    sessions = query.all()

    result = [
        {
            "id": s.id,
            "coach_id": str(s.coach_id),
            "date": s.date,
            "course": s.course_name,
            "start": "TBD", 
            "end": "TBD",
            "location": "TBD",
        }
        for s in sessions
    ]

    return jsonify(result), 200


@coach_bp.route("/summary", methods=["GET"])
def get_coach_summary():
    coach_id = request.args.get("coach_id")
    if not coach_id:
        return jsonify({
            "courseSummaries": [],
            "monthlyStats": [],
            "totalSessions": 0,
            "totalIncome": 0,
            "avgRate": 0
        }), 200

    # --------------------------
    # COURSE SUMMARY
    # --------------------------
    course_data = (
        db.session.query(
            ClassSession.course_name,
            func.count(ClassSession.id).label("sessions"),
            func.avg(ClassSession.hourly_rate).label("hourly_rate")
        )
        .filter(ClassSession.coach_id == coach_id)
        .group_by(ClassSession.course_name)
        .all()
    )

    course_summaries = []
    total_sessions = 0
    total_income = 0

    for index, c in enumerate(course_data):
        income = c.sessions * c.hourly_rate
        total_sessions += c.sessions
        total_income += income

        course_summaries.append({
            "id": index + 1,
            "name": c.course_name,
            "sessions": c.sessions,
            "hourlyRate": int(c.hourly_rate)
        })

    avg_rate = int(total_income / total_sessions) if total_sessions else 0

    # --------------------------
    # MONTHLY STATS
    # --------------------------
    monthly_data = (
        db.session.query(
            func.strftime("%m", ClassSession.date).label("month"),
            func.count(ClassSession.id).label("sessions"),
            func.sum(ClassSession.hourly_rate).label("income")
        )
        .filter(ClassSession.coach_id == coach_id)
        .group_by("month")
        .all()
    )

    monthly_stats = [
        {
            "month": m.month,
            "sessions": m.sessions,
            "income": int(m.income)
        }
        for m in monthly_data
    ]

    return jsonify({
        "courseSummaries": course_summaries,
        "monthlyStats": monthly_stats,
        "totalSessions": total_sessions,
        "totalIncome": total_income,
        "avgRate": avg_rate
    })
    
    
@coach_bp.route("/courses", methods=["GET"])
def get_coach_courses():
    coach_id = request.args.get("coach_id")

    courses = Course.query.filter_by(coach_id=coach_id).all()

    return jsonify([
        {
            "id": c.id,
            "title": c.title,
            "time": c.time
        }
        for c in courses
    ])
    
@coach_bp.route("/students", methods=["GET"])
def get_students_by_course():
    course_id = request.args.get("course_id")

    students = Student.query.filter_by(course_id=course_id).all()

    return jsonify([
        {
            "id": s.id,
            "name": s.name,
            "credits": s.credits
        }
        for s in students
    ])