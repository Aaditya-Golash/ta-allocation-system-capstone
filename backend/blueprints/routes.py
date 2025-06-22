def register_blueprints(app):
    from backend.blueprints.auth.authentication import auth_bp
    from backend.blueprints.students.student import students_bp
    from backend.blueprints.instructors.instructor import instructors_bp
    from backend.blueprints.taCoordinators.coordinator import (
        ta_coordinators_bp
    )
    from backend.blueprints.admin.admin import admin_bp
    from backend.blueprints.students.blank import blank_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(instructors_bp)
    app.register_blueprint(ta_coordinators_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(blank_bp)
