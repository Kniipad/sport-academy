from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # สำคัญมาก สำหรับเชื่อมกับ Next.js

# mock user (ยังไม่ใช้ SQL)
users = [
    {
        "id": 1,
        "email": "test@gmail.com",
        "password": "1234"
    }
]

@app.route("/")
def home():
    return jsonify({"message": "Backend is running"})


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
                    "email": user["email"]
                }
            }), 200

    return jsonify({"message": "Invalid email or password"}), 401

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
    if not name or not email or not password:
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


if __name__ == "__main__":
    app.run(debug=True)