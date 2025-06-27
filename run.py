# from app import create_app, db

# app = create_app()
# app.config["DEBUG"] = True


# with app.app_context():
#    db.create_all()

#if __name__ == '__main__':
#    app.run(debug=True, host='0.0.0.0',port=5001)

#below is to avoid signing in everytime

from app import create_app, db
from werkzeug.security import generate_password_hash
from app.seed import seed
from app.models import (
    User, Role, RoleEnum, UserRole, Course, CourseSchedule, LabSchedule, TARequest,
    InstructorRequestQuestion, InstructorRequestResponse, TAApplication,
    TAAssignment, InstructorReviewQuestion, TAReview, StudentApplicationQuestion,
    StudentApplicationResponse, Date, StudentProfile, StudentAvailability,
    ExportLog
)

app = create_app()
app.config["DEBUG"] = True
print("DB:", app.config["SQLALCHEMY_DATABASE_URI"])

with app.app_context():
    db.create_all()

    # Create dev admin user if not already exists
    dev_email = "devadmin@ubc.ca"
    existing_user = User.query.filter_by(email=dev_email).first()
    if not existing_user:
        dev_user = User(
            id =1,
            cwl="devadmin",
            firstname="Dev",
            lastname="Admin",
            email=dev_email,
            password_hash=generate_password_hash("password123"),
            role=RoleEnum.admin
        )
        db.session.add(dev_user)
        db.session.commit()
        print("✅ Dev admin created: email=devadmin@ubc.ca, password=password123")
    else:
        print("ℹ️ Dev admin already exists.")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0',port=5001)
