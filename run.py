from app import create_app, db
from app.seed import seed
from app.models import (
    User, Role, UserRole, Course, CourseSchedule, LabSchedule, TARequest,
    InstructorRequestQuestion, InstructorRequestResponse, TAApplication,
    TAAssignment, InstructorReviewQuestion, TAReview, StudentApplicationQuestion,
    StudentApplicationResponse, Date, StudentProfile, StudentAvailability,
    ExportLog
)

app = create_app()
app.config["DEBUG"] = True


with app.app_context():
    db.create_all()
    # seed()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0',port=5001)
