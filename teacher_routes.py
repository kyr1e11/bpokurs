from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Teacher

teacher_bp = Blueprint('teachers', __name__, url_prefix='/api/teachers')


@teacher_bp.route('', methods=['POST'])
@jwt_required()
def create_teacher():
    """
    Создать нового преподавателя
    ---
    tags:
      - Teachers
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
          properties:
            first_name:
              type: string
              example: Иван
            last_name:
              type: string
              example: Петров
            email:
              type: string
              format: email
              example: ivan@example.com
            phone:
              type: string
              example: "+7 (999) 123-45-67"
            department:
              type: string
              example: Кафедра информатики
            is_active:
              type: boolean
              default: true
    responses:
      201:
        description: Преподаватель успешно создан
        schema:
          type: object
          properties:
            message:
              type: string
            teacher:
              type: object
      400:
        description: Неверные данные или преподаватель уже существует
      401:
        description: Не авторизован
    """
    data = request.get_json()
    
    # Validation
    if not data or not data.get('first_name') or not data.get('last_name') or not data.get('email'):
        return jsonify({
            'message': 'Missing required fields: first_name, last_name, email'
        }), 400
    
    # Check if email already exists
    if Teacher.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400
    
    # Create new teacher
    teacher = Teacher(
        first_name=data['first_name'],
        last_name=data['last_name'],
        email=data['email'],
        phone=data.get('phone'),
        department=data.get('department'),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(teacher)
    db.session.commit()
    
    return jsonify({
        'message': 'Teacher created successfully',
        'teacher': teacher.to_dict()
    }), 201


@teacher_bp.route('', methods=['GET'])
def get_all_teachers():
    """
    Получить всех преподавателей
    ---
    tags:
      - Teachers
    responses:
      200:
        description: Список всех преподавателей
        schema:
          type: object
          properties:
            teachers:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    teachers = Teacher.query.all()
    return jsonify({
        'teachers': [teacher.to_dict() for teacher in teachers],
        'total': len(teachers)
    }), 200


@teacher_bp.route('/<int:teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """
    Получить преподавателя по ID
    ---
    tags:
      - Teachers
    parameters:
      - in: path
        name: teacher_id
        type: integer
        required: true
        description: ID преподавателя
    responses:
      200:
        description: Информация о преподавателе
        schema:
          type: object
      404:
        description: Преподаватель не найден
    """
    teacher = Teacher.query.get(teacher_id)
    
    if not teacher:
        return jsonify({'message': 'Teacher not found'}), 404
    
    return jsonify(teacher.to_dict()), 200


@teacher_bp.route('/<int:teacher_id>', methods=['PUT'])
@jwt_required()
def update_teacher(teacher_id):
    """
    Обновить преподавателя
    ---
    tags:
      - Teachers
    security:
      - Bearer: []
    parameters:
      - in: path
        name: teacher_id
        type: integer
        required: true
        description: ID преподавателя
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
            phone:
              type: string
            department:
              type: string
            is_active:
              type: boolean
    responses:
      200:
        description: Преподаватель успешно обновлен
        schema:
          type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
      404:
        description: Преподаватель не найден
    """
    data = request.get_json()
    
    teacher = Teacher.query.get(teacher_id)
    
    if not teacher:
        return jsonify({'message': 'Teacher not found'}), 404
    
    # Update fields
    if 'first_name' in data:
        teacher.first_name = data['first_name']
    if 'last_name' in data:
        teacher.last_name = data['last_name']
    if 'email' in data:
        # Check if new email already exists
        existing = Teacher.query.filter_by(email=data['email']).first()
        if existing and existing.id != teacher_id:
            return jsonify({'message': 'Email already exists'}), 400
        teacher.email = data['email']
    if 'phone' in data:
        teacher.phone = data['phone']
    if 'department' in data:
        teacher.department = data['department']
    if 'is_active' in data:
        teacher.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Teacher updated successfully',
        'teacher': teacher.to_dict()
    }), 200


@teacher_bp.route('/<int:teacher_id>', methods=['DELETE'])
@jwt_required()
def delete_teacher(teacher_id):
    """
    Удалить преподавателя
    ---
    tags:
      - Teachers
    security:
      - Bearer: []
    parameters:
      - in: path
        name: teacher_id
        type: integer
        required: true
        description: ID преподавателя
    responses:
      200:
        description: Преподаватель успешно удален
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Не авторизован
      404:
        description: Преподаватель не найден
    """
    teacher = Teacher.query.get(teacher_id)
    
    if not teacher:
        return jsonify({'message': 'Teacher not found'}), 404
    
    db.session.delete(teacher)
    db.session.commit()
    
    return jsonify({'message': 'Teacher deleted successfully'}), 200