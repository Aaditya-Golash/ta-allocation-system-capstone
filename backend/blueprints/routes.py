from backend.blueprints.auth import auth_bp
from backend.blueprints.instructors import instructors_bp
from backend.blueprints.students import students_bp
from backend.blueprints.taCoordinators import taCoordinators_bp
from backend.blueprints.admin import admin_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(instructors_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(taCoordinators_bp)
    app.register_blueprint(admin_bp)
