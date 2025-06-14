from .auth.routes import auth_bp
from .students.routes import students_bp
from .instructors.routes import instructors_bp
from .taCoordinators.routes import taCoordinator_bp
from .admin.routes import admin_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp, url_prefix='/students')
    app.register_blueprint(instructors_bp, url_prefix='/instructors')
    app.register_blueprint(taCoordinator_bp, url_prefix='/coordinators')
    app.register_blueprint(admin_bp, url_prefix='/admin')
