from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from datetime import datetime
from models import db, Class, Course, Classroom, Teacher

class_bp = Blueprint('classes', __name__, url_prefix='/api/classes')


@class_bp.route('', methods=['POST'])
@jwt_required()
def create_class():
    """
    Создать новое занятие
    ---
    tags:
      - Classes
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required:
            - name
            - day_of_week
            - start_time
            - end_time
            - course_id
            - classroom_id
            - teacher_id
          properties:
            name:
              type: string
              example: Лекция по программированию
            day_of_week:
              type: integer
              minimum: 0
              maximum: 6
              example: 1
            start_time:
              type: string
              pattern: "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"
              example: "09:00"
            end_time:
              type: string
              pattern: "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"
              example: "10:30"
            class_type:
              type: string
              enum: [lecture, seminar, lab]
              default: lecture
            course_id:
              type: integer
              example: 1
            classroom_id:
              type: integer
              example: 1
            teacher_id:
              type: integer
              example: 1
            is_active:
              type: boolean
              default: true
    responses:
      201:
        description: Занятие успешно создано
        schema:
          type: object
          properties:
            message:
              type: string
            class:
              type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
      404:
        description: Связанные сущности не найдены
    """
    data = request.get_json()
    
    # Validation
    if not data or not data.get('name') or not data.get('day_of_week') or \
       not data.get('start_time') or not data.get('end_time') or \
       not data.get('course_id') or not data.get('classroom_id') or not data.get('teacher_id'):
        return jsonify({
            'message': 'Missing required fields: name, day_of_week, start_time, end_time, course_id, classroom_id, teacher_id'
        }), 400
    
    # Validate related entities exist
    if not Course.query.get(data['course_id']):
        return jsonify({'message': 'Course not found'}), 404
    
    if not Classroom.query.get(data['classroom_id']):
        return jsonify({'message': 'Classroom not found'}), 404
    
    if not Teacher.query.get(data['teacher_id']):
        return jsonify({'message': 'Teacher not found'}), 404
    
    # Parse time strings
    try:
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
    except ValueError:
        return jsonify({'message': 'Invalid time format. Use HH:MM'}), 400
    
    # Create new class
    new_class = Class(
        name=data['name'],
        day_of_week=data['day_of_week'],
        start_time=start_time,
        end_time=end_time,
        class_type=data.get('class_type', 'lecture'),
        course_id=data['course_id'],
        classroom_id=data['classroom_id'],
        teacher_id=data['teacher_id'],
        is_active=data.get('is_active', True)
    )
    
    db.session.add(new_class)
    db.session.commit()
    
    return jsonify({
        'message': 'Class created successfully',
        'class': new_class.to_dict()
    }), 201


@class_bp.route('', methods=['GET'])
def get_all_classes():
    """
    Получить все занятия
    ---
    tags:
      - Classes
    responses:
      200:
        description: Список всех занятий
        schema:
          type: object
          properties:
            classes:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    classes = Class.query.all()
    return jsonify({
        'classes': [cls.to_dict() for cls in classes],
        'total': len(classes)
    }), 200


@class_bp.route('/<int:class_id>', methods=['GET'])
def get_class(class_id):
    """
    Получить занятие по ID
    ---
    tags:
      - Classes
    parameters:
      - in: path
        name: class_id
        type: integer
        required: true
        description: ID занятия
    responses:
      200:
        description: Информация о занятии
        schema:
          type: object
      404:
        description: Занятие не найдено
    """
    cls = Class.query.get(class_id)
    
    if not cls:
        return jsonify({'message': 'Class not found'}), 404
    
    return jsonify(cls.to_dict()), 200


@class_bp.route('/<int:class_id>', methods=['PUT'])
@jwt_required()
def update_class(class_id):
    """
    Обновить занятие
    ---
    tags:
      - Classes
    security:
      - Bearer: []
    parameters:
      - in: path
        name: class_id
        type: integer
        required: true
        description: ID занятия
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            day_of_week:
              type: integer
            start_time:
              type: string
            end_time:
              type: string
            class_type:
              type: string
            course_id:
              type: integer
            classroom_id:
              type: integer
            teacher_id:
              type: integer
            is_active:
              type: boolean
    responses:
      200:
        description: Занятие успешно обновлено
        schema:
          type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
      404:
        description: Занятие или связанные сущности не найдены
    """
    data = request.get_json()
    
    cls = Class.query.get(class_id)
    
    if not cls:
        return jsonify({'message': 'Class not found'}), 404
    
    # Update fields
    if 'name' in data:
        cls.name = data['name']
    if 'day_of_week' in data:
        cls.day_of_week = data['day_of_week']
    if 'start_time' in data:
        try:
            cls.start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'message': 'Invalid start_time format. Use HH:MM'}), 400
    if 'end_time' in data:
        try:
            cls.end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'message': 'Invalid end_time format. Use HH:MM'}), 400
    if 'class_type' in data:
        cls.class_type = data['class_type']
    if 'course_id' in data:
        if not Course.query.get(data['course_id']):
            return jsonify({'message': 'Course not found'}), 404
        cls.course_id = data['course_id']
    if 'classroom_id' in data:
        if not Classroom.query.get(data['classroom_id']):
            return jsonify({'message': 'Classroom not found'}), 404
        cls.classroom_id = data['classroom_id']
    if 'teacher_id' in data:
        if not Teacher.query.get(data['teacher_id']):
            return jsonify({'message': 'Teacher not found'}), 404
        cls.teacher_id = data['teacher_id']
    if 'is_active' in data:
        cls.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Class updated successfully',
        'class': cls.to_dict()
    }), 200


@class_bp.route('/<int:class_id>', methods=['DELETE'])
@jwt_required()
def delete_class(class_id):
    """
    Удалить занятие
    ---
    tags:
      - Classes
    security:
      - Bearer: []
    parameters:
      - in: path
        name: class_id
        type: integer
        required: true
        description: ID занятия
    responses:
      200:
        description: Занятие успешно удалено
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Не авторизован
      404:
        description: Занятие не найдено
    """
    cls = Class.query.get(class_id)
    
    if not cls:
        return jsonify({'message': 'Class not found'}), 404
    
    db.session.delete(cls)
    db.session.commit()
    
    return jsonify({'message': 'Class deleted successfully'}), 200