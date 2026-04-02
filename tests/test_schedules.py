"""
Unit tests for Schedules module
Модульные тесты для расписания
"""
import pytest
from app import create_app


@pytest.fixture
def app():
    """Create test application"""
    app = create_app('testing')
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


def test_get_today_schedule(client):
    """Тест получения расписания на сегодня"""
    response = client.get('/api/schedules/today')
    
    assert response.status_code == 200
    assert 'day_of_week' in response.get_json()
    assert 'schedules' in response.get_json()


def test_get_week_schedule(client):
    """Тест получения расписания на неделю"""
    response = client.get('/api/schedules/week')
    
    assert response.status_code == 200
    assert 'schedules' in response.get_json()


def test_get_student_schedule(client):
    """Тест получения расписания студента"""
    # Сначала создаем студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    client.post('/api/students', json=student_data)
    
    # Получаем расписание студента
    response = client.get('/api/schedules/student/1')
    
    assert response.status_code == 200
    assert 'schedules' in response.get_json()


def test_get_teacher_schedule(client):
    """Тест получения расписания преподавателя"""
    # Сначала создаем преподавателя
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    client.post('/api/teachers', json=teacher_data)
    
    # Получаем расписание преподавателя
    response = client.get('/api/schedules/teacher/1')
    
    assert response.status_code == 200
    assert 'schedules' in response.get_json()


def test_get_classroom_status(client):
    """Тест получения статуса аудитории"""
    # Сначала создаем аудиторию
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    client.post('/api/classrooms', json=classroom_data)
    
    # Получаем статус аудитории
    response = client.get('/api/schedules/classroom/1/status')
    
    assert response.status_code == 200
    assert 'schedules' in response.get_json()


def test_get_student_schedule_not_found(client):
    """Тест получения расписания несуществующего студента"""
    response = client.get('/api/schedules/student/999999')
    
    assert response.status_code == 404
    assert 'Student not found' in response.get_json()['message']


def test_get_teacher_schedule_not_found(client):
    """Тест получения расписания несуществующего преподавателя"""
    response = client.get('/api/schedules/teacher/999999')
    
    assert response.status_code == 404
    assert 'Teacher not found' in response.get_json()['message']


def test_get_classroom_status_not_found(client):
    """Тест получения статуса несуществующей аудитории"""
    response = client.get('/api/schedules/classroom/999999/status')
    
    assert response.status_code == 404
    assert 'Classroom not found' in response.get_json()['message']