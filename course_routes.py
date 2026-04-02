from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Course

course_bp = Blueprint('courses', __name__, url_prefix='/api/courses')


@course_bp.route('', methods=['POST'])
@jwt_required()
def create_course():
    """
    Создать новый курс
    ---
    tags:
      - Courses
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required:
            - name
            - code
          properties:
            name:
              type: string
              example: Программирование
            code:
              type: string
              example: PROG101
            description:
              type: string
              example: Курс программирования на Python
            credits:
              type: integer
              example: 4
    responses:
      201:
        description: Курс успешно создан
        schema:
          type: object
          properties:
            message:
              type: string
            course:
              type: object
      400:
        description: Неверные данные или код курса уже существует
      401:
        description: Не авторизован
    """
    data = request.get_json()
    
    # Validation
    if not data or not data.get('name') or not data.get('code'):
        return jsonify({'message': 'Missing required fields: name and code'}), 400
    
    # Check if course code already exists
    if Course.query.filter_by(code=data['code']).first():
        return jsonify({'message': 'Course code already exists'}), 400
    
    # Create new course
    course = Course(
        name=data['name'],
        code=data['code'],
        description=data.get('description'),
        credits=data.get('credits', 0)
    )
    
    db.session.add(course)
    db.session.commit()
    
    return jsonify({
        'message': 'Course created successfully',
        'course': course.to_dict()
    }), 201


@course_bp.route('', methods=['GET'])
def get_all_courses():
    """
    Получить все курсы
    ---
    tags:
      - Courses
    responses:
      200:
        description: Список всех курсов
        schema:
          type: object
          properties:
            courses:
              type: array
              items:
                type: object
            total:
              type: integer
    """
    courses = Course.query.all()
    return jsonify({
        'courses': [course.to_dict() for course in courses],
        'total': len(courses)
    }), 200


@course_bp.route('/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """
    Получить курс по ID
    ---
    tags:
      - Courses
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
        description: ID курса
    responses:
      200:
        description: Информация о курсе
        schema:
          type: object
      404:
        description: Курс не найден
    """
    course = Course.query.get(course_id)
    
    if not course:
        return jsonify({'message': 'Course not found'}), 404
    
    return jsonify(course.to_dict()), 200


@course_bp.route('/<int:course_id>', methods=['PUT'])
@jwt_required()
def update_course(course_id):
    """
    Обновить курс
    ---
    tags:
      - Courses
    security:
      - Bearer: []
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
        description: ID курса
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            code:
              type: string
            description:
              type: string
            credits:
              type: integer
    responses:
      200:
        description: Курс успешно обновлен
        schema:
          type: object
      400:
        description: Неверные данные
      401:
        description: Не авторизован
      404:
        description: Курс не найден
    """
    data = request.get_json()
    
    course = Course.query.get(course_id)
    
    if not course:
        return jsonify({'message': 'Course not found'}), 404
    
    # Update fields
    if 'name' in data:
        course.name = data['name']
    if 'code' in data:
        # Check if new code already exists (and it's not the same course)
        existing_course = Course.query.filter_by(code=data['code']).first()
        if existing_course and existing_course.id != course_id:
            return jsonify({'message': 'Course code already exists'}), 400
        course.code = data['code']
    if 'description' in data:
        course.description = data['description']
    if 'credits' in data:
        course.credits = data['credits']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Course updated successfully',
        'course': course.to_dict()
    }), 200


@course_bp.route('/<int:course_id>', methods=['DELETE'])
@jwt_required()
def delete_course(course_id):
    """
    Удалить курс
    ---
    tags:
      - Courses
    security:
      - Bearer: []
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
        description: ID курса
    responses:
      200:
        description: Курс успешно удален
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Не авторизован
      404:
        description: Курс не найден
    """
    course = Course.query.get(course_id)
    
    if not course:
        return jsonify({'message': 'Course not found'}), 404
    
    db.session.delete(course)
    db.session.commit()
    
    return jsonify({'message': 'Course deleted successfully'}), 200