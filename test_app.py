"""
Simple test script to verify the Schedule Management System API
"""
import requests
import json

BASE_URL = "http://localhost:5000"


def print_response(response, title):
    """Print formatted response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except(json.JSONDecodeError, KeyError):
        print(f"Response: {response.text}")


def test_api():
    """Test the API endpoints"""
    
    # 1. Test root endpoint
    print("\n" + "="*60)
    print("Testing Root Endpoint")
    print("="*60)
    response = requests.get(f"{BASE_URL}/")
    print_response(response, "Root Endpoint")
    
    # 2. Test health endpoint
    response = requests.get(f"{BASE_URL}/health")
    print_response(response, "Health Check")
    
    # 3. Register a new user
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123",
        "role": "admin"
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
    print_response(response, "Register User")
    
    # 4. Login
    login_data = {
        "username": "testuser",
        "password": "test123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    print_response(response, "Login")
    
    # Get token for authenticated requests
    if response.status_code == 200:
        token = response.json()['access_token']
        headers = {"Authorization": f"Bearer {token}"}
    else:
        print("\nFailed to login. Skipping authenticated tests.")
        return
    
    # 5. Create a course
    course_data = {
        "name": "Программирование",
        "code": "PROG101",
        "description": "Курс программирования на Python",
        "credits": 4
    }
    response = requests.post(f"{BASE_URL}/api/courses", json=course_data, headers=headers)
    print_response(response, "Create Course")
    
    # Get course ID
    if response.status_code == 201:
        course_id = response.json()['course']['id']
    else:
        course_id = 1
    
    # 6. Get all courses
    response = requests.get(f"{BASE_URL}/api/courses")
    print_response(response, "Get All Courses")
    
    # 7. Get specific course
    response = requests.get(f"{BASE_URL}/api/courses/{course_id}")
    print_response(response, "Get Course by ID")
    
    # 8. Create a classroom
    classroom_data = {
        "name": "Аудитория 101",
        "building": "Главный корпус",
        "floor": 1,
        "capacity": 30,
        "equipment": "Проектор, доска"
    }
    response = requests.post(f"{BASE_URL}/api/classrooms", json=classroom_data, headers=headers)
    print_response(response, "Create Classroom")
    
    # Get classroom ID
    if response.status_code == 201:
        classroom_id = response.json()['classroom']['id']
    else:
        classroom_id = 1
    
    # 9. Get all classrooms
    response = requests.get(f"{BASE_URL}/api/classrooms")
    print_response(response, "Get All Classrooms")
    
    # 10. Create a teacher
    teacher_data = {
        "first_name": "Иван",
        "last_name": "Петров",
        "email": "ivan@example.com",
        "department": "Кафедра информатики"
    }
    response = requests.post(f"{BASE_URL}/api/teachers", json=teacher_data, headers=headers)
    print_response(response, "Create Teacher")
    
    # Get teacher ID
    if response.status_code == 201:
        teacher_id = response.json()['teacher']['id']
    else:
        teacher_id = 1
    
    # 11. Create a student
    student_data = {
        "first_name": "Анна",
        "last_name": "Сидорова",
        "email": "anna@example.com",
        "student_id": "STU001",
        "group": "Группа 1",
        "year": 1
    }
    response = requests.post(f"{BASE_URL}/api/students", json=student_data, headers=headers)
    print_response(response, "Create Student")
    
    
    # 12. Create a class
    class_data = {
        "name": "Лекция по программированию",
        "day_of_week": 1,
        "start_time": "09:00",
        "end_time": "10:30",
        "class_type": "lecture",
        "course_id": course_id,
        "classroom_id": classroom_id,
        "teacher_id": teacher_id
    }
    response = requests.post(f"{BASE_URL}/api/classes", json=class_data, headers=headers)
    print_response(response, "Create Class")
    
    # 13. Get all classes
    response = requests.get(f"{BASE_URL}/api/classes")
    print_response(response, "Get All Classes")
    
    # 14. Get today's schedule
    response = requests.get(f"{BASE_URL}/api/schedules/today")
    print_response(response, "Get Today's Schedule")
    
    # 15. Get week schedule
    response = requests.get(f"{BASE_URL}/api/schedules/week")
    print_response(response, "Get Week Schedule")
    
    # 16. Get teacher schedule
    response = requests.get(f"{BASE_URL}/api/schedules/teacher/{teacher_id}")
    print_response(response, "Get Teacher Schedule")
    
    # 17. Get classroom status
    response = requests.get(f"{BASE_URL}/api/schedules/classroom/{classroom_id}/status")
    print_response(response, "Get Classroom Status")
    
    # 18. Update course
    update_data = {
        "name": "Программирование на Python",
        "description": "Обновленное описание курса"
    }
    response = requests.put(f"{BASE_URL}/api/courses/{course_id}", json=update_data, headers=headers)
    print_response(response, "Update Course")
    
    # 19. Delete course
    response = requests.delete(f"{BASE_URL}/api/courses/{course_id}", headers=headers)
    print_response(response, "Delete Course")
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)


if __name__ == "__main__":
    print("Starting API Tests...")
    print("Make sure the application is running on http://localhost:5000")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    input()
    
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to the server.")
        print("Please make sure the application is running: python app.py")
    except Exception as e:
        print(f"\nERROR: {e}")