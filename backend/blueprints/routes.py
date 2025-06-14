from app.backend.blueprints.auth import auth_bp
from app.backend.blueprints.instructors import instructors_bp
from app.backend.blueprints.students import students_bp
from app.backend.blueprints.taCoordinators import taCoordinators_bp
from app.backend.blueprints.admin import admin_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(instructors_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(taCoordinators_bp)
    app.register_blueprint(admin_bp)
