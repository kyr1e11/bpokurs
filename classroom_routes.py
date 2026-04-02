from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Classroom

classroom_bp = Blueprint('classrooms', __name__, url_prefix='/api/classrooms')


@classroom_bp.route('', methods=['POST'])
@jwt_required()
def create_classroom():
    """
    Создать новую аудиторию
    ---
    tags:
      - Classrooms
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required:
            - name
          properties:
            name:
              type: string
              example: Аудитория 101
            building:
              type: string
              example: Главный корпус
            floor:
              type: integer
              example: 1
            capacity:
              type: integer
              example: 30
            equipment:
              type: string
              example: Проектор, доска
            is_active:
              type: boolean
              default: true
    responses:
      201:
        description: Аудитория успешно создана
        schema:
          type: object
          properties:
            message:
              type: string
            classroom:
              type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
    """
    data = request.get_json()
    
    # Validation
    if not data or not data.get('name'):
        return jsonify({'message': 'Missing required field: name'}), 400
    
    # Create new classroom
    classroom = Classroom(
        name=data['name'],
        building=data.get('building'),
        floor=data.get('floor'),
        capacity=data.get('capacity', 0),
        equipment=data.get('equipment'),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(classroom)
    db.session.commit()
    
    return jsonify({
        'message': 'Classroom created successfully',
        'classroom': classroom.to_dict()
    }), 201


@classroom_bp.route('', methods=['GET'])
def get_all_classrooms():
    """
    Получить все аудитории
    ---
    tags:
      - Classrooms
    responses:
      200:
        description: Список всех аудиторий
        schema:
          type: object
          properties:
            classrooms:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    classrooms = Classroom.query.all()
    return jsonify({
        'classrooms': [classroom.to_dict() for classroom in classrooms],
        'total': len(classrooms)
    }), 200


@classroom_bp.route('/<int:classroom_id>', methods=['GET'])
def get_classroom(classroom_id):
    """
    Получить аудиторию по ID
    ---
    tags:
      - Classrooms
    parameters:
      - in: path
        name: classroom_id
        type: integer
        required: true
        description: ID аудитории
    responses:
      200:
        description: Информация об аудитории
        schema:
          type: object
      404:
        description: Аудитория не найдена
    """
    classroom = Classroom.query.get(classroom_id)
    
    if not classroom:
        return jsonify({'message': 'Classroom not found'}), 404
    
    return jsonify(classroom.to_dict()), 200


@classroom_bp.route('/<int:classroom_id>', methods=['PUT'])
@jwt_required()
def update_classroom(classroom_id):
    """
    Обновить аудиторию
    ---
    tags:
      - Classrooms
    security:
      - Bearer: []
    parameters:
      - in: path
        name: classroom_id
        type: integer
        required: true
        description: ID аудитории
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            building:
              type: string
            floor:
              type: integer
            capacity:
              type: integer
            equipment:
              type: string
            is_active:
              type: boolean
    responses:
      200:
        description: Аудитория успешно обновлена
        schema:
          type: object
      401:
        description: Не авторизован
      404:
        description: Аудитория не найдена
    """
    data = request.get_json()
    
    classroom = Classroom.query.get(classroom_id)
    
    if not classroom:
        return jsonify({'message': 'Classroom not found'}), 404
    
    # Update fields
    if 'name' in data:
        classroom.name = data['name']
    if 'building' in data:
        classroom.building = data['building']
    if 'floor' in data:
        classroom.floor = data['floor']
    if 'capacity' in data:
        classroom.capacity = data['capacity']
    if 'equipment' in data:
        classroom.equipment = data['equipment']
    if 'is_active' in data:
        classroom.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Classroom updated successfully',
        'classroom': classroom.to_dict()
    }), 200


@classroom_bp.route('/<int:classroom_id>', methods=['DELETE'])
@jwt_required()
def delete_classroom(classroom_id):
    """
    Удалить аудиторию
    ---
    tags:
      - Classrooms
    security:
      - Bearer: []
    parameters:
      - in: path
        name: classroom_id
        type: integer
        required: true
        description: ID аудитории
    responses:
      200:
        description: Аудитория успешно удалена
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Не авторизован
      404:
        description: Аудитория не найдена
    """
    classroom = Classroom.query.get(classroom_id)
    
    if not classroom:
        return jsonify({'message': 'Classroom not found'}), 404
    
    db.session.delete(classroom)
    db.session.commit()
    
    return jsonify({'message': 'Classroom deleted successfully'}), 200