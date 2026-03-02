from flask import Blueprint, jsonify , request
from extensions import db
from models.course import Course
from models.payment import Payment
from models.attendance import Attendance
from datetime import datetime
from models.notification import Notification

student_bp = Blueprint("student", __name__, url_prefix="/student")

@student_bp.route("/", methods=["GET"], strict_slashes=False)
def get_student_courses():
    return jsonify([
        {
            "id": 1,
            "title": "Badminton",
            "total_sessions": 20,
            "attended_sessions": 12,
            "start_date": "2026-01-10",
            "end_date": "2026-03-10",
            "next_class_date": "2026-02-28"
        }
    ])
    
@student_bp.route("/courses", methods=["GET"])
def get_courses():
    courses = Course.query.all()

    result = []
    for c in courses:
        result.append({
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "price": c.price,
            "totalSessions": c.total_sessions,  # 👈 ต้องตรงกับ frontend
            "sport": c.sport,
            "level": c.level
        })

    return jsonify(result)

@student_bp.route("/courses/<int:id>", methods=["GET"])
def get_course_detail(id):
    course = Course.query.get(id)

    if not course:
        return jsonify({"error": "Course not found"}), 404

    return jsonify({
        "id": course.id,
        "title": course.title,
        "description": course.description,
        "price": course.price,
        "totalSessions": course.total_sessions,
    })
    
    
@student_bp.route("/payment", methods=["POST"])
def create_payment():
    course_id = request.form.get("course_id")
    transaction_ref = request.form.get("transaction_ref")
    slip = request.files.get("slip")

    if not course_id:
        return {"error": "Missing course_id"}, 400

    course = Course.query.get(course_id)
    if not course:
        return {"error": "Course not found"}, 404

    # ตอนนี้ยังไม่เซฟไฟล์จริง (ทำ mock ก่อน)
    payment = Payment(
        course_id=course.id,
        course_title=course.title,
        amount=course.price,
        status="pending"
    )

    db.session.add(payment)
    db.session.commit()

    return jsonify({
        "message": "Payment submitted",
        "payment_id": payment.id
    }), 201

@student_bp.route("/payment", methods=["GET"])
def get_payments():
    # In a real app, we would filter by student_id
    # student_id = request.args.get("student_id")
    payments_list = Payment.query.all()

    return jsonify([
        {
            "id": p.id,
            "course": p.course_title,
            "amount": p.amount,
            "status": p.status
        }
        for p in payments_list
    ])


@student_bp.route("/attendance", methods=["GET"])
def get_attendance():
    course_id = request.args.get("course_id", type=int)

    query = Attendance.query

    if course_id:
        query = query.filter_by(course_id=course_id)

    records = query.all()

    result = [
        {
            "id": r.id,
            "date": r.date.strftime("%Y-%m-%d"),
            "status": r.status
        }
        for r in records
    ]

    return jsonify(result), 200


@student_bp.route("/attendance", methods=["POST"])
def create_attendance():
    data = request.json

    student_id = data.get("student_id")
    course_id = data.get("course_id")
    status = data.get("status")  # present / absent

    if not student_id or not course_id or not status:
        return {"error": "Missing data"}, 400

    if status not in ["present", "absent"]:
        return {"error": "Invalid status"}, 400

    attendance = Attendance(
        student_id=student_id,
        course_id=course_id,
        date=datetime.today(),
        status=status
    )

    db.session.add(attendance)
    db.session.commit()
    return {
        "message": "Attendance recorded",
        "id": attendance.id
    }, 201
    
@student_bp.route("/notifications", methods=["GET"])
def get_notifications():
    student_id = request.args.get("student_id")

    notifications = Notification.query.filter_by(
        student_id=student_id
    ).all()

    return jsonify([
        {
            "id": n.id,
            "type": n.type,
            "title": n.title,
            "message": n.message,
            "date": n.date.strftime("%Y-%m-%d"),
            "read": n.read
        }
        for n in notifications
    ])