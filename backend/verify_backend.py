import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_home():
    print("Testing Home...")
    try:
        res = requests.get(f"{BASE_URL}/")
        print("Response:", res.json())
    except Exception as e:
        print("Error:", e)

def test_register():
    print("\nTesting Registration...")
    data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123",
        "dob": "1990-01-01",
        "role": "student"
    }
    try:
        res = requests.post(f"{BASE_URL}/register", json=data)
        print("Response:", res.status_code, res.json())
    except Exception as e:
        print("Error:", e)

def test_login():
    print("\nTesting Login...")
    data = {
        "email": "test@example.com",
        "password": "password123"
    }
    try:
        res = requests.post(f"{BASE_URL}/login", json=data)
        print("Response:", res.status_code, res.json())
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    print("Beginning Verification...")
    test_home()
    test_register()
    test_login()
