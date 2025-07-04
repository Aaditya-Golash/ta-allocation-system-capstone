def register_blueprints(app):
    from app.backend.blueprints.auth.authentication import auth_bp
    from app.backend.blueprints.students.student import students_bp
    from app.backend.blueprints.instructors.instructor import instructors_bp
    from app.backend.blueprints.taCoordinators.coordinator import ta_coordinators_bp
    from app.backend.blueprints.admin.admin import admin_bp
    from app.backend.blueprints.students.blank import blank_bp
    from app.backend.blueprints.misc.misc import misc_bp
    from app.backend.blueprints.settings.settings import settings_bp
    # app/settings/routes.py
    from app.extensions import db  # instead of from app import db

    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(instructors_bp)
    app.register_blueprint(ta_coordinators_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(blank_bp)
    app.register_blueprint(misc_bp)
    app.register_blueprint(settings_bp)