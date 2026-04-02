from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Student

student_bp = Blueprint('students', __name__, url_prefix='/api/students')


@student_bp.route('', methods=['POST'])
@jwt_required()
def create_student():
    """
    Создать нового студента
    ---
    tags:
      - Students
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required:
            - first_name
            - last_name
            - email
            - student_id
          properties:
            first_name:
              type: string
              example: Анна
            last_name:
              type: string
              example: Сидорова
            email:
              type: string
              format: email
              example: anna@example.com
            student_id:
              type: string
              example: STU001
            group:
              type: string
              example: Группа 1
            year:
              type: integer
              example: 1
            is_active:
              type: boolean
              default: true
    responses:
      201:
        description: Студент успешно создан
        schema:
          type: object
          properties:
            message:
              type: string
            student:
              type: object
      400:
        description: Неверные данные или студент уже существует
      401:
        description: Не авторизован
    """
    data = request.get_json()
    
    # Validation
    if not data or not data.get('first_name') or not data.get('last_name') or \
       not data.get('email') or not data.get('student_id'):
        return jsonify({
            'message': 'Missing required fields: first_name, last_name, email, student_id'
        }), 400
    
    # Check if email already exists
    if Student.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400
    
    # Check if student_id already exists
    if Student.query.filter_by(student_id=data['student_id']).first():
        return jsonify({'message': 'Student ID already exists'}), 400
    
    # Create new student
    student = Student(
        first_name=data['first_name'],
        last_name=data['last_name'],
        email=data['email'],
        student_id=data['student_id'],
        group=data.get('group'),
        year=data.get('year'),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(student)
    db.session.commit()
    
    return jsonify({
        'message': 'Student created successfully',
        'student': student.to_dict()
    }), 201


@student_bp.route('', methods=['GET'])
def get_all_students():
    """
    Получить всех студентов
    ---
    tags:
      - Students
    responses:
      200:
        description: Список всех студентов
        schema:
          type: object
          properties:
            students:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    students = Student.query.all()
    return jsonify({
        'students': [student.to_dict() for student in students],
        'total': len(students)
    }), 200


@student_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """
    Получить студента по ID
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID студента
    responses:
      200:
        description: Информация о студенте
        schema:
          type: object
      404:
        description: Студент не найден
    """
    student = Student.query.get(student_id)
    
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    
    return jsonify(student.to_dict()), 200


@student_bp.route('/<int:student_id>', methods=['PUT'])
@jwt_required()
def update_student(student_id):
    """
    Обновить студента
    ---
    tags:
      - Students
    security:
      - Bearer: []
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID студента
      - in: body
        name: body
        schema:
          type: object
          properties:
            first_name:
              type: string
            last_name:
              type: string
            email:
              type: string
            student_id:
              type: string
            group:
              type: string
            year:
              type: integer
            is_active:
              type: boolean
    responses:
      200:
        description: Студент успешно обновлен
        schema:
          type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
      404:
        description: Студент не найден
    """
    data = request.get_json()
    
    student = Student.query.get(student_id)
    
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    
    # Update fields
    if 'first_name' in data:
        student.first_name = data['first_name']
    if 'last_name' in data:
        student.last_name = data['last_name']
    if 'email' in data:
        # Check if new email already exists
        existing = Student.query.filter_by(email=data['email']).first()
        if existing and existing.id != student_id:
            return jsonify({'message': 'Email already exists'}), 400
        student.email = data['email']
    if 'student_id' in data:
        # Check if new student_id already exists
        existing = Student.query.filter_by(student_id=data['student_id']).first()
        if existing and existing.id != student_id:
            return jsonify({'message': 'Student ID already exists'}), 400
        student.student_id = data['student_id']
    if 'group' in data:
        student.group = data['group']
    if 'year' in data:
        student.year = data['year']
    if 'is_active' in data:
        student.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Student updated successfully',
        'student': student.to_dict()
    }), 200


@student_bp.route('/<int:student_id>', methods=['DELETE'])
@jwt_required()
def delete_student(student_id):
    """
    Удалить студента
    ---
    tags:
      - Students
    security:
      - Bearer: []
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID студента
    responses:
      200:
        description: Студент успешно удален
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Не авторизован
      404:
        description: Студент не найден
    """
    student = Student.query.get(student_id)
    
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    
    db.session.delete(student)
    db.session.commit()
    
    return jsonify({'message': 'Student deleted successfully'}), 200