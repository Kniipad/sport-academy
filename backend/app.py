from flask import Flask, request, jsonify 
from extensions import db
from models.player import Player
from flask_cors import CORS
from models.users import User
from models import Coach
from models.payment import Payment
from routes.admin import admin_bp
from routes.student import student_bp
from models.attendance import Attendance
from routes.coach import coach_bp
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sports.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False



CORS(app)
db.init_app(app) 
app.register_blueprint(admin_bp , url_prefix="/admin")
app.register_blueprint(student_bp , url_prefix="/student") 
app.register_blueprint(coach_bp, url_prefix="/coach")

# Mock users list removed - using Database instead



@app.route("/")
def home():
    return jsonify({"message": "Backend is running"})

@app.route("/players", methods=["GET"])
def get_players():
    players = Player.query.all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
        }
        for p in players
    ])
    
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"message": "No data provided"}), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Email and password required"}), 400

    user = User.query.filter_by(email=email).first()

    if user and check_password_hash(user.password_hash, password):
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role
            }
        }), 200

    # Hardcoded admin check for convenience if DB is empty or for initial setup
    if email == "admin@sports.com" and password == "admin123":
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": 0,
                "email": "admin@sports.com",
                "role": "admin"
            }
        }), 200

    return jsonify({"message": "Invalid email or password"}), 401

@app.route("/login", methods=["GET"])
def login_get():
    return "Login route is working"


@app.route("/register", methods=["POST"])
def register():
    data = request.json

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    dob = data.get("dob")
    phone = data.get("phone")
    role = data.get("role")
    sports = data.get("sports")

    if not name or not email or not password or not dob:
        return jsonify({"message": "Missing required fields"}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"message": "Email already exists"}), 400

    new_user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        dob=dob,
        phone=phone,
        role=role,
        status="active"
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


if __name__ == "__main__":
    with app.app_context():
        db.create_all()   # 🔥 สร้าง table
    app.run(debug=True)