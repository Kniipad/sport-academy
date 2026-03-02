import requests

BASE_URL = "http://127.0.0.1:5000"

def test_coach_attendance():
    print("Testing Coach Attendance Check-in...")
    data = {
        "course_id": 1,
        "student_id": 1
    }
    try:
        res = requests.post(f"{BASE_URL}/coach/attendance", json=data)
        print("POST Status:", res.status_code)
        print("POST Response:", res.json())
        
        print("\nTesting Coach Attendance GET...")
        res_get = requests.get(f"{BASE_URL}/coach/attendance", params={"course_id": 1})
        print("GET Status:", res_get.status_code)
        print("GET Response:", res_get.json())
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_coach_attendance()
