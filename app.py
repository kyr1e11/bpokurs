from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flasgger import Swagger
from config import config
from models import db

# Import blueprints
from auth_routes import auth_bp
from course_routes import course_bp
from classroom_routes import classroom_bp
from class_routes import class_bp
from schedule_routes import schedule_bp
from student_routes import student_bp
from teacher_routes import teacher_bp
from coverage_routes import coverage_bp


def create_app(config_name='development'):
    """Create and configure Flask application"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    JWTManager(app)
    CORS(app)
    
    # Initialize Swagger
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": 'apispec',
                "route": '/apispec.json',
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/"
    }
    
    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Schedule Management System API",
            "description": "API для управления учебным расписанием",
            "contact": {
                "developer": "Your Name"
            },
            "version": "1.0.0"
        },
        "host": "localhost:5000",
        "basePath": "/",
        "schemes": [
            "http"
        ],
        "consumes": [
            "application/json"
        ],
        "produces": [
            "application/json"
        ],
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "JWT токен в формате: Bearer <token>"
            }
        }
    }
    
    Swagger(app, config=swagger_config, template=swagger_template)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(classroom_bp)
    app.register_blueprint(class_bp)
    app.register_blueprint(schedule_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(coverage_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Root endpoint
    @app.route('/')
    def index():
        return {
            'message': 'Schedule Management System API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'courses': '/api/courses',
                'classrooms': '/api/classrooms',
                'classes': '/api/classes',
                'schedules': '/api/schedules',
                'students': '/api/students',
                'teachers': '/api/teachers',
                'coverage': '/api/coverage',
                'swagger': '/apidocs/'
            }
        }
    
    # Health check endpoint
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    
    return app


if __name__ == '__main__':
    app = create_app('development')
    app.run(host='0.0.0.0', port=5000, debug=True)