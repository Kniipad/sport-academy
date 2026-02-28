from flask import Flask, request, jsonify
from extensions import db
from models.player import Player
from flask_cors import CORS
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sports.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
CORS(app) 
db.init_app(app) 
users = [
    {
        "id": 1,
        "name": "Admin",
        "email": "admin@sports.com",
        "password": "admin123",
        "role": "admin"
    }
]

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
        # ตรวจสอบ user
    for user in users:
        if user["email"] == email and user["password"] == password:
            return jsonify({
                "message": "Login successful",
                "user": {
                    "id": user["id"],
                    "email": user["email"],
                    "role": user["role"]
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

    # ✅ เช็คข้อมูลจำเป็น
    if not name or not email or not password or not dob:
        return jsonify({"message": "Missing required fields"}), 400

    # ✅ เช็ค email ซ้ำ
    for user in users:
        if user["email"] == email:
            return jsonify({"message": "Email already exists"}), 400

    new_user = {
        "id": len(users) + 1,
        "name": name,
        "email": email,
        "password": password,  # ⚠️ ของจริงควร hash
        "dob": dob,
        "phone": phone,
        "role": role,
        "sports": sports,
    }

    users.append(new_user)

    print("New user:", new_user)

    return jsonify({"message": "User registered successfully"}), 201

@app.route("/admin", methods=["GET"])
def admin_dashboard():
    return jsonify({"message": "Welcome Admin"}), 200

@app.route("/admin", methods=["POST"])
def admin_dashboard_post():
    data = request.json
    email = data.get("email")

    for user in users:
        if user["email"] == email and user["role"] == "admin":
            return jsonify({"message": "Welcome Admin"}), 200

    return jsonify({"message": "Unauthorized"}), 403



if __name__ == "__main__":
    with app.app_context():
        db.create_all()   # 🔥 สร้าง table
    app.run(debug=True)