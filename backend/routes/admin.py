from flask import Blueprint, jsonify, request
from extensions import db
from models.users import User
from models.coach import Coach


courses = [
    {"id": 1, "name": "Football Basic"},
    {"id": 2, "name": "Basketball Advance"},
]


coaches = [
    {
        "id": 1,
        "name": "Coach A",
        "email": "coachA@mail.com",
        "expertise": ["Badminton"],
        "status": "active",
        "totalCourses": 3,
    }
]

payments = [
    {
        "id": 1,
        "name": "Ninee",
        "course": "Badminton",
        "amount": 4900,
        "slipUrl": "/slip.jpg",
        "status": "pending",
        "approvedAt": None
    },
    {
        "id": 2,
        "name": "Nannam",
        "course": "Football",
        "amount": 3500,
        "slipUrl": "/slip.jpg",
        "status": "pending",
        "approvedAt": None
    }
]

finance_items = []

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
    users = User.query.all()
    return jsonify([
        {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "status": "active"
        }
        for user in users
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
@admin_bp.route("/", methods=["GET"])
def admin_dashboard():
    return jsonify({
        "message": "Welcome to Admin Dashboard"
    })


# ===============================
# Courses
# ===============================
# -------- GET ALL COURSES --------
@admin_bp.route("/course", methods=["GET"])
def get_courses():
    return jsonify(courses)

# -------- ADD COURSE --------
@admin_bp.route("/course", methods=["POST"])
def add_course():
    data = request.json

    new_course = {
        "id": len(courses) + 1,
        "name": data.get("name")
    }

    courses.append(new_course)

    return jsonify(new_course), 201

# -------- DELETE COURSE --------
@admin_bp.route("/course/<int:id>", methods=["DELETE"])
def delete_course(id):
    global courses
    courses = [c for c in courses if c["id"] != id]

    return jsonify({"message": "Deleted successfully"})


# ===============================
# Coaches
# ===============================
# -------- GET ALL COACHES --------
@admin_bp.route("/coach", methods=["GET"])
def get_coaches():
    return jsonify(coaches)


# -------- ADD COACH --------
@admin_bp.route("/coach", methods=["POST"])
def add_coach():
    data = request.json

    new_coach = {
        "id": len(coaches) + 1,
        "name": data.get("name"),
        "email": data.get("email"),
        "expertise": data.get("expertise", []),
        "status": "active",
        "totalCourses": 0,
    }

    coaches.append(new_coach)
    return jsonify(new_coach), 201


# ===============================
# Payments
# ===============================
# -------- GET ALL PAYMENTS --------
@admin_bp.route("/payment", methods=["GET"])
def get_payments():
    return jsonify(payments)


# -------- APPROVE PAYMENT --------
@admin_bp.route("/payment/<int:id>/approve", methods=["PUT"])
def approve_payment(id):
    from datetime import datetime

    for p in payments:
        if p["id"] == id:
            p["status"] = "approved"
            p["approvedAt"] = datetime.now().isoformat()

            # auto add revenue
            finance_items.append({
                "id": len(finance_items) + 1,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "name": "Course Payment",
                "description": p["course"],
                "amount": p["amount"],
                "type": "revenue"
            })

            return jsonify(p)

    return jsonify({"error": "Payment not found"}), 404
