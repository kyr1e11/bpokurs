from flask import Blueprint, jsonify
from datetime import datetime
from models import Class, Student, Teacher, Classroom

schedule_bp = Blueprint('schedules', __name__, url_prefix='/api/schedules')


@schedule_bp.route('/student/<int:student_id>', methods=['GET'])
def get_student_schedule(student_id):
    """
    Получить расписание студента
    ---
    tags:
      - Schedules
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID студента
    responses:
      200:
        description: Расписание студента
        schema:
          type: object
          properties:
            student:
              type: object
            schedule:
              type: array
              items:
                type: object
            total:
              type: integer
      404:
        description: Студент не найден
    """
    student = Student.query.get(student_id)
    
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    
    # Get all classes for this student
    classes = student.classes
    
    return jsonify({
        'student': student.to_dict(),
        'schedule': [cls.to_dict() for cls in classes],
        'total': len(classes)
    }), 200


@schedule_bp.route('/teacher/<int:teacher_id>', methods=['GET'])
def get_teacher_schedule(teacher_id):
    """
    Получить расписание преподавателя
    ---
    tags:
      - Schedules
    parameters:
      - in: path
        name: teacher_id
        type: integer
        required: true
        description: ID преподавателя
    responses:
      200:
        description: Расписание преподавателя
        schema:
          type: object
          properties:
            teacher:
              type: object
            schedule:
              type: array
              items:
                type: object
            total:
              type: integer
      404:
        description: Преподаватель не найден
    """
    teacher = Teacher.query.get(teacher_id)
    
    if not teacher:
        return jsonify({'message': 'Teacher not found'}), 404
    
    # Get all classes for this teacher
    classes = Class.query.filter_by(teacher_id=teacher_id).all()
    
    return jsonify({
        'teacher': teacher.to_dict(),
        'schedule': [cls.to_dict() for cls in classes],
        'total': len(classes)
    }), 200


@schedule_bp.route('/classroom/<int:classroom_id>/status', methods=['GET'])
def get_classroom_status(classroom_id):
    """
    Получить статус аудитории
    ---
    tags:
      - Schedules
    parameters:
      - in: path
        name: classroom_id
        type: integer
        required: true
        description: ID аудитории
    responses:
      200:
        description: Статус аудитории
        schema:
          type: object
          properties:
            classroom:
              type: object
            current_day:
              type: integer
            current_time:
              type: string
            current_class:
              type: object
            upcoming_classes:
              type: array
              items:
                type: object
            total_upcoming:
              type: integer
      404:
        description: Аудитория не найдена
    """
    classroom = Classroom.query.get(classroom_id)
    
    if not classroom:
        return jsonify({'message': 'Classroom not found'}), 404
    
    # Get current day of week (0 = Monday, 6 = Sunday)
    current_day = datetime.now().weekday()
    current_time = datetime.now().time()
    
    # Get all classes for this classroom on current day
    classes = Class.query.filter_by(
        classroom_id=classroom_id,
        day_of_week=current_day,
        is_active=True
    ).order_by(Class.start_time).all()
    
    # Determine current class and upcoming classes
    current_class = None
    upcoming_classes = []
    
    for cls in classes:
        if cls.start_time <= current_time <= cls.end_time:
            current_class = cls.to_dict()
        elif cls.start_time > current_time:
            upcoming_classes.append(cls.to_dict())
    
    return jsonify({
        'classroom': classroom.to_dict(),
        'current_day': current_day,
        'current_time': current_time.strftime('%H:%M'),
        'current_class': current_class,
        'upcoming_classes': upcoming_classes[:5],  # Next 5 classes
        'total_upcoming': len(upcoming_classes)
    }), 200


@schedule_bp.route('/today', methods=['GET'])
def get_today_classes():
    """
    Получить занятия на сегодня
    ---
    tags:
      - Schedules
    responses:
      200:
        description: Занятия на сегодня
        schema:
          type: object
          properties:
            day_of_week:
              type: integer
            date:
              type: string
              format: date
            classes:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    # Get current day of week
    current_day = datetime.now().weekday()
    
    # Get all classes for today
    classes = Class.query.filter_by(
        day_of_week=current_day,
        is_active=True
    ).order_by(Class.start_time).all()
    
    return jsonify({
        'day_of_week': current_day,
        'date': datetime.now().strftime('%Y-%m-%d'),
        'classes': [cls.to_dict() for cls in classes],
        'total': len(classes)
    }), 200


@schedule_bp.route('/week', methods=['GET'])
def get_week_classes():
    """
    Получить расписание на неделю
    ---
    tags:
      - Schedules
    responses:
      200:
        description: Расписание на неделю
        schema:
          type: object
          properties:
            week_start:
              type: string
              format: date
            schedule:
              type: object
              additionalProperties:
                type: array
                items:
                  type: object
            total_classes:
              type: integer
    """
    # Get all active classes for the week
    classes = Class.query.filter_by(is_active=True).order_by(
        Class.day_of_week, Class.start_time
    ).all()
    
    # Group by day of week
    week_schedule = {day: [] for day in range(7)}
    for cls in classes:
        week_schedule[cls.day_of_week].append(cls.to_dict())
    
    return jsonify({
        'week_start': datetime.now().strftime('%Y-%m-%d'),
        'schedule': week_schedule,
        'total_classes': len(classes)
    }), 200