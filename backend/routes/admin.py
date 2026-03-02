from flask import Blueprint, jsonify, request
from extensions import db
from models.users import User
from models.coach import Coach
from models.payment import Payment
from models.course import Course

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required():
    role = request.headers.get("Role")

    if role != "admin":
        return False
    return True

@admin_bp.route("/users", methods=["GET"])
def get_users():
    if not admin_required():
        return jsonify({"message": "Unauthorized"}), 403
    users_list = User.query.all()
    return jsonify([
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "status": user.status
        }
        for user in users_list
    ])
@admin_bp.route("/users", methods=["POST"])
def create_user():
    if not admin_required():
        return jsonify({"message": "Unauthorized"}), 403

    data = request.get_json()

    if not data.get("name") or not data.get("email") or not data.get("role"):
        return jsonify({"message": "Missing fields"}), 400

    # เช็ค email ซ้ำ
    existing = User.query.filter_by(email=data["email"]).first()
    if existing:
        return jsonify({"message": "Email already exists"}), 400

    new_user = User(
        name=data["name"],
        email=data["email"],
        role=data["role"],
        status="active"
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
        "role": new_user.role,
        "status": new_user.status
    }), 201

# ===============================
# Dashboard
# ===============================
@admin_bp.route("/", methods=["GET"], strict_slashes=False)
def admin_dashboard():
    return jsonify({
        "message": "Welcome to Admin Dashboard"
    })




# -------- GET COURSES --------
@admin_bp.route("/course", methods=["GET"])
def get_courses():
    courses = Course.query.all()

    return jsonify([
        {
            "id": c.id,
            "name": c.title,
            "price": c.price,
            "description": c.description
        }
        for c in courses
    ])

# -------- ADD COURSE --------
@admin_bp.route("/course", methods=["POST"])
def add_course():
    data = request.json

    new_course = Course(
        title=data.get("name"),
        price=data.get("price", 0),
        description=data.get("description", "")
    )

    db.session.add(new_course)
    db.session.commit()

    return jsonify({"id": new_course.id, "name": new_course.title}), 201

# -------- DELETE COURSE --------
@admin_bp.route("/course/<int:id>", methods=["DELETE"])
def delete_course(id):
    course = Course.query.get(id)
    if course:
        db.session.delete(course)
        db.session.commit()
        return jsonify({"message": "Deleted successfully"})
    return jsonify({"error": "Course not found"}), 404


# ===============================
# Coaches
# ===============================
# -------- GET ALL COACHES --------
@admin_bp.route("/coach", methods=["GET"])
def get_coaches():
    coaches_list = Coach.query.all()
    return jsonify([
        {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "expertise": c.expertise,
            "status": c.status,
            "totalCourses": c.total_courses
        }
        for c in coaches_list
    ])


# -------- ADD COACH --------
@admin_bp.route("/coach", methods=["POST"])
def add_coach():
    data = request.json

    new_coach = Coach(
        name=data.get("name"),
        email=data.get("email"),
        expertise=data.get("expertise"),
        status="active"
    )

    db.session.add(new_coach)
    db.session.commit()
    
    return jsonify({
        "id": new_coach.id,
        "name": new_coach.name,
        "email": new_coach.email
    }), 201


# ===============================
# Payments
# ===============================
# -------- GET ALL PAYMENTS --------
@admin_bp.route("/payment", methods=["GET"])
def get_payments():
    payments_list = Payment.query.all()
    return jsonify([
        {
            "id": p.id,
            "course": p.course_title,
            "amount": p.amount,
            "status": p.status,
            "createdAt": p.created_at.isoformat() if p.created_at else None
        }
        for p in payments_list
    ])


# -------- APPROVE PAYMENT --------
@admin_bp.route("/payment/<int:id>/approve", methods=["PUT"])
def approve_payment(id):
    payment = Payment.query.get(id)
    if not payment:
        return jsonify({"error": "Payment not found"}), 404

    payment.status = "approved"
    db.session.commit()

    return jsonify({
        "id": payment.id,
        "status": payment.status
    })
