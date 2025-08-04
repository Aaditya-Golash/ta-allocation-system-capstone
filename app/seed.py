import secrets
from app.models import StudentDepartmentPreference, StudentSchedule, db 
from datetime import time, date, datetime, timezone
from app.models import (
    User, Role, UserRole, Course, CourseSchedule, LabSchedule, TARequest,
    InstructorRequestQuestion, InstructorRequestResponse, TAApplication,
    TAAssignment, InstructorReviewQuestion, TAReview, StudentApplicationQuestion,
    StudentApplicationResponse, Date, StudentProfile, StudentAvailability,
    ExportLog, DayOfWeek, TARequestStatus, ApplicationStatus, AssignmentStatus, QuestionType, ExportType, Term
)
from flask_security.utils import hash_password

def seed():

    try:

        roles = [
            Role(name='student'),
            Role(name='instructor'),
            Role(name='scheduler'),
            Role(name='admin'),
        ]
        db.session.add_all(roles)
        db.session.commit()  # Commit so roles get IDs assigned

        #TODO the seeding probably needs to be changed for Users to use the datastore.
        # 2. Insert users
        users = [
            User(email='superuser@gmail.com', firstname='Student', lastname='One', password=hash_password('password'), student_number='12345678', student_program='Computer Science', student_year=4, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='instructor@gmail.com', firstname='Instructor', lastname='One', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='coordinatortas@gmail.com', firstname='Scheduler', lastname='One', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='adm.tas31@gmail.com', firstname='Admin', lastname='One', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='student@gmail.com', firstname='Student', lastname='Two', password=hash_password('password'), student_number='87654321', student_program='Mathematics', student_year=4, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='Instructor2@gmail.com', firstname='Instructor', lastname='Two', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='scheduler2@gmail.com', firstname='Scheduler', lastname='Two', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='admin2@gmail.com', firstname='Admin', lastname='Two', password=hash_password('password'), profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='student2@gmail.com', firstname='Betty', lastname='Salem', password=hash_password('password'), student_number='10000001', student_program='Computer Science', student_year=2, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='master@gmail.com', firstname='Inez', lastname='Bolter', password=hash_password('password'), student_number='10000002', student_program='Mathematics', student_year=3, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='phd@gmail.com', firstname='Taylor', lastname='Swift', password=hash_password('password'), student_number='10000003', student_program='Physics', student_year=4, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16)),
            User(email='student3@gmail.com', firstname='Cassandra', lastname='Robin', password=hash_password('password'), student_number='10000004', student_program='Data Science', student_year=5, profile_picture_data=None, active=True, fs_uniquifier=secrets.token_hex(16))
        ]
        db.session.add_all(users)
        db.session.commit()

        # Map name -> role_id
        role_map = {role.name: role.id for role in db.session.query(Role).all()}

        # Map users
        users = db.session.query(User).all()

        # Create UserRole entries
        user_roles = [
            UserRole(user_id=users[0].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[0].id, role_id=role_map['instructor'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[0].id, role_id=role_map['scheduler'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[0].id, role_id=role_map['admin'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[1].id, role_id=role_map['instructor'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[2].id, role_id=role_map['scheduler'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[3].id, role_id=role_map['admin'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[4].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[5].id, role_id=role_map['instructor'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[6].id, role_id=role_map['scheduler'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[7].id, role_id=role_map['admin'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[8].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[9].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[10].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc)),
            UserRole(user_id=users[11].id, role_id=role_map['student'], created_at=datetime.now(timezone.utc))
        ]
        db.session.add_all(user_roles)
        db.session.commit()

        department_preferences = [
            StudentDepartmentPreference(student_id=users[0].id, department_code='COSC', rank=1),
            StudentDepartmentPreference(student_id=users[0].id, department_code='STAT', rank=2),
            StudentDepartmentPreference(student_id=users[0].id, department_code='MATH', rank=3),

            StudentDepartmentPreference(student_id=users[4].id, department_code='COSC', rank=1),
            StudentDepartmentPreference(student_id=users[4].id, department_code='STAT', rank=2),
            StudentDepartmentPreference(student_id=users[4].id, department_code='MATH', rank=3),

            StudentDepartmentPreference(student_id=users[8].id, department_code='COSC', rank=1),
            StudentDepartmentPreference(student_id=users[8].id, department_code='MATH', rank=2),
            StudentDepartmentPreference(student_id=users[8].id, department_code='PHYS', rank=3),

            StudentDepartmentPreference(student_id=users[9].id, department_code='MATH', rank=1),
            StudentDepartmentPreference(student_id=users[9].id, department_code='COSC', rank=2),
            StudentDepartmentPreference(student_id=users[9].id, department_code='STAT', rank=3),

            StudentDepartmentPreference(student_id=users[10].id, department_code='PHYS', rank=1),
            StudentDepartmentPreference(student_id=users[10].id, department_code='COSC', rank=2),
            StudentDepartmentPreference(student_id=users[10].id, department_code='MATH', rank=3),

            StudentDepartmentPreference(student_id=users[11].id, department_code='DATA', rank=1),
            StudentDepartmentPreference(student_id=users[11].id, department_code='COSC', rank=2),
            StudentDepartmentPreference(student_id=users[11].id, department_code='STAT', rank=3),
        ]

        db.session.add_all(department_preferences)
        db.session.commit()

        student_schedules = [
            StudentSchedule(student_id=users[0].id, day_of_week='Monday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[0].id, day_of_week='Wednesday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[0].id, day_of_week='Friday', start_time=time(14, 0), end_time=time(15, 30)),

            StudentSchedule(student_id=users[4].id, day_of_week='Monday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[4].id, day_of_week='Wednesday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[4].id, day_of_week='Friday', start_time=time(14, 0), end_time=time(15, 30)),

            StudentSchedule(student_id=users[8].id, day_of_week='Tuesday', start_time=time(11, 0), end_time=time(12, 30)),
            StudentSchedule(student_id=users[8].id, day_of_week='Thursday', start_time=time(13, 0), end_time=time(14, 30)),
            StudentSchedule(student_id=users[8].id, day_of_week='Friday', start_time=time(10, 0), end_time=time(11, 30)),

            StudentSchedule(student_id=users[9].id, day_of_week='Monday', start_time=time(15, 0), end_time=time(16, 30)),
            StudentSchedule(student_id=users[9].id, day_of_week='Wednesday', start_time=time(13, 0), end_time=time(14, 30)),
            StudentSchedule(student_id=users[9].id, day_of_week='Thursday', start_time=time(8, 0), end_time=time(9, 30)),

            StudentSchedule(student_id=users[10].id, day_of_week='Monday', start_time=time(10, 0), end_time=time(12, 0)),
            StudentSchedule(student_id=users[10].id, day_of_week='Tuesday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[10].id, day_of_week='Thursday', start_time=time(15, 0), end_time=time(17, 0)),

            StudentSchedule(student_id=users[11].id, day_of_week='Wednesday', start_time=time(9, 0), end_time=time(10, 30)),
            StudentSchedule(student_id=users[11].id, day_of_week='Friday', start_time=time(11, 0), end_time=time(12, 30)),
            StudentSchedule(student_id=users[11].id, day_of_week='Tuesday', start_time=time(14, 0), end_time=time(15, 30)),
        ]

        db.session.add_all(student_schedules)
        db.session.commit()


        # 3. Insert terms
        terms = [
            Term(code='2025W2', name='Winter2 2025', start_date=date(2025, 9, 1), end_date=date(2025, 12, 15)),
            Term(code='2025W1', name='Winter1 2025', start_date=date(2025, 1, 1), end_date=date(2025, 4, 30)),
            Term(code='2025S', name='Summer 2025', start_date=date(2025, 5, 1), end_date=date(2025, 8, 31)),
        ]
        db.session.add_all(terms)
        db.session.commit()

        # 4. Insert courses
        courses = [
            Course(course_code='COSC101', title='Intro to Programming', term='2025W2', section='001', instructor_id=users[1].id, category='Computer Science'),
            Course(course_code='COSC222', title='Data Structures', term='2025W2', section='001', instructor_id=users[1].id, category='Computer Science'),
            Course(course_code='COSC304', title='Intro to Databases', term='2025W2', section='001', instructor_id=users[1].id, category='Computer Science'),
            Course(course_code='STAT121', title='Elementary Statistics', term='2025W2', section='001', instructor_id=users[5].id, category='Statistics'),
            Course(course_code='STAT203', title='Statistics for Life Sciences', term='2025W2', section='001', instructor_id=users[1].id, category='Statistics'),
            Course(course_code='MATH100', title='Differential Calculus', term='2025W2', section='001', instructor_id=users[1].id, category='Mathematics'),
            Course(course_code='MATH221', title='Matrix Algebra', term='2025W2', section='001', instructor_id=users[5].id, category='Mathematics'),
            Course(course_code='MATH317', title='Probability and Statistics', term='2025W2', section='001', instructor_id=users[1].id, category='Mathematics'),
            Course(course_code='PHYS111', title='Introductory Physics I', term='2025W2', section='001', instructor_id=users[1].id, category='Physics'),
            Course(course_code='PHYS117', title='Electricity, Magnetism, and Waves', term='2025W2', section='001', instructor_id=users[5].id, category='Physics'),
            Course(course_code='PHYS215', title='Thermodynamics and Modern Physics', term='2025W2', section='001', instructor_id=users[5].id, category='Physics'),
                    
        ]
        db.session.add_all(courses)
        db.session.commit()

        course_schedules = [
            CourseSchedule(
                course_id=1,
                day_of_week=DayOfWeek.Monday,
                start_time=time(9, 0),
                end_time=time(10, 30)
            ),
            CourseSchedule(
                course_id=2,
                day_of_week=DayOfWeek.Wednesday,
                start_time=time(9, 0),
                end_time=time(10, 30)
            ),
            CourseSchedule(
                course_id=3,
                day_of_week=DayOfWeek.Friday,
                start_time=time(9, 0),
                end_time=time(10, 30)
            ),
        ]
        db.session.add_all(course_schedules)
        db.session.commit()

        lab_schedules = []
        courses = Course.query.all()

        for course in courses:
            lab_schedules.extend([
                LabSchedule(
                    course_id=course.id,
                    section='Lab1',
                    day_of_week=DayOfWeek.Monday,
                    start_time=time(14, 0),
                    end_time=time(15, 30),
                    term_code='2025W2'
                ),
                LabSchedule(
                    course_id=course.id,
                    section='Lab2',
                    day_of_week=DayOfWeek.Wednesday,
                    start_time=time(16, 0),
                    end_time=time(17, 30),
                    term_code='2025W2'
                )
            ])

        db.session.add_all(lab_schedules)
        db.session.commit()

        ta_requests = [
            TARequest(
                instructor_id=2,
                course_id=1,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=1,
                course_id=2,
                status=TARequestStatus.Filled,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=2,
                course_id=8,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=1,
                course_id=9,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=1,
                course_id=6,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=6,
                course_id=7,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=6,
                course_id=10,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 8, 10)
            ),
            TARequest(
                instructor_id=6,
                course_id=3,
                status=TARequestStatus.Pending,
                application_deadline=date(2025, 7, 24)
            )
        ]
        db.session.add_all(ta_requests)
        db.session.commit()

        
        instr_questions_data = [
            ('Course', 'dropdown', True, 1, None),
            ('Number of Teaching Assistant Requested', 'text', True, 2, None),
            ('Minimum Grade Point Average', 'text', True, 3, None),
            ('Does the student need to have taken the course before', 'radio', True, 4, 'Yes, No'),
            ('Minimum Grade in This Course', 'dropdown', True, 5, '95%, 90%, 85%, 80%, 75%, 70%, 65%'),
            ('How recently should the TA have taken this course?', 'dropdown', True, 6, 'This term, Last term, Within the last year, More than a year ago'),
            ('Required Academic Level:', 'dropdown', True, 7, "Undergraduate, Master's, PhD"),
            ('Is previous TA Experience Preferred?', 'radio', True, 8, 'Yes, No'),
            ('Specific students you would like to request:', 'text', True, 9, None),
            ('Minimum TA Rating:', 'dropdown', False, 10, '5, 4, 3, 2, 1'),
            ('Preferred TA Roles:', 'checkbox', True, 11, 'Lab Support, Office Hours, Leading Tutorials,  Grading'),
        ]
        instructor_request_questions = [
            InstructorRequestQuestion(
                question_text=q[0],
                question_type=q[1],
                is_required=q[2],
                order_index=q[3],
                choices=q[4],
            ) for q in instr_questions_data
        ]
        db.session.add_all(instructor_request_questions)
        db.session.commit()

        sample_question = InstructorRequestQuestion.query.filter_by(
            question_text="Number of Teaching Assistant Requested"
        ).first()

        instructor_responses = [
            InstructorRequestResponse(
                request_id=1,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "2",
                    "min_gpa": "3.2",
                    "min_grade": "A-",
                    "how_recent": "More than a year ago",
                    "academic_level": "Year 3",
                    "must_have_taken": True,
                    "has_tad_before": False,
                    "min_rating": "4.0",
                    "preferred_roles": ["Grading", "Office Hours"],
                    "preferred_students": "Student One" 
                }
            ),
            InstructorRequestResponse(
                request_id=2,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "1",
                    "min_gpa": "3.0",
                    "min_grade": "B+",
                    "how_recent": "Within the last year",
                    "academic_level": "Year 4",
                    "must_have_taken": False,
                    "has_tad_before": True,
                    "min_rating": "3",
                    "preferred_roles": ["Lab Support"]
                }
            ),
            InstructorRequestResponse(
                request_id=3,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "18",
                    "min_gpa": "3.0",
                    "min_grade": "B+",
                    "how_recent": "Within the last year",
                    "academic_level": "Year 2",
                    "must_have_taken": False,
                    "has_tad_before": True,
                    "min_rating": "3",
                    "preferred_roles": ["Lab Support"]
                }
            ),
            InstructorRequestResponse(
                request_id=4,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "3",
                    "min_gpa": "3.0",
                    "min_grade": "B+",
                    "how_recent": "Within the last year",
                    "academic_level": "Year 4",
                    "must_have_taken": False,
                    "has_tad_before": True,
                    "min_rating": "3",
                    "preferred_roles": ["Lab Support"]
                }
            ),
            InstructorRequestResponse(
                request_id=5,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "2",
                    "min_gpa": "3.2",
                    "min_grade": "B-",
                    "how_recent": "Last term",
                    "academic_level": "Masters",
                    "must_have_taken": True,
                    "has_tad_before": False,
                    "min_rating": "4.0",
                    "preferred_roles": ["Grading", "Office Hours"],
                    "preferred_students": "Student One" 
                }
            ),
            InstructorRequestResponse(
                request_id=6,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "2",
                    "min_gpa": "3.2",
                    "min_grade": "A+",
                    "how_recent": "More than a year ago",
                    "academic_level": "PhD",
                    "must_have_taken": True,
                    "has_tad_before": False,
                    "min_rating": "3.0",
                    "preferred_roles": ["Grading", "Office Hours"],
                    "preferred_students": "Student One" 
                }
            ),
            InstructorRequestResponse(
                request_id=7,
                r_question_id=sample_question.id,
                r_responses_details={
                    "num_tas": "2",
                    "min_gpa": "3.5",
                    "min_grade": "A+",
                    "how_recent": "Within the last year",
                    "academic_level": "Year 4",
                    "must_have_taken": True,
                    "has_tad_before": False,
                    "min_rating": "3.0",
                    "preferred_roles": ["Grading", "Office Hours"],
                    "preferred_students": "Student Two" 
                }
            )
        ]
        db.session.add_all(instructor_responses)
        db.session.commit()


        ta_applications = [
            TAApplication(
                student_id=1,
                course_id=1,
                status=ApplicationStatus.Pending
            ),
            TAApplication(
                student_id=1,
                course_id=6,
                status=ApplicationStatus.Pending
            ),
            TAApplication(
                student_id=1,
                course_id=4,
                status=ApplicationStatus.Pending
            ),
            TAApplication(
                student_id=1,
                course_id=9,
                status=ApplicationStatus.Pending
            ),
            TAApplication(
                student_id=1,
                course_id=2,
                status=ApplicationStatus.Hired
            ),
            TAApplication(
                student_id=5,
                course_id=3,
                status=ApplicationStatus.Pending
            ),
            TAApplication(
                student_id=users[8].id, 
                course_id=1, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[8].id, 
                course_id=2, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[8].id, 
                course_id=3, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[9].id, 
                course_id=6, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[9].id, 
                course_id=7, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[9].id, 
                course_id=8, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[10].id, 
                course_id=9, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[10].id, 
                course_id=10, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[10].id, 
                course_id=11, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[11].id, 
                course_id=3, 
                status=ApplicationStatus.Pending
                ),
            TAApplication(
                student_id=users[11].id, 
                course_id=6, 
                status=ApplicationStatus.Pending
                ),
        ]
        db.session.add_all(ta_applications)
        db.session.commit()

        ta_assignments = [
            TAAssignment(
                student_id=1,
                course_id=1,
                scheduler_id=3,
                admin_id=4,
                staff_email="student101@example.com",
                assignment_start_date=date(2025, 9, 1),
                assignment_end_date=date(2025, 12, 15),
                lab_section="Lab1",
                is_active=True,
                auto_expire=True,
                expired_by_admin=False,
                status=AssignmentStatus.Pending
            ),
            TAAssignment(
                student_id=1,
                course_id=2,
                scheduler_id=3,
                admin_id=4,
                staff_email="student102@example.com",
                assignment_start_date=date(2025, 9, 1),
                assignment_end_date=date(2025, 12, 15),
                lab_section="Lab2",
                is_active=True,
                auto_expire=False,
                expired_by_admin=False,
                status=AssignmentStatus.Accepted
            ),
            TAAssignment(
                student_id=1,
                course_id=1,
                scheduler_id=3,
                admin_id=4,
                staff_email="student102@example.com",
                assignment_start_date=date(2025, 9, 1),
                assignment_end_date=date(2025, 12, 15),
                lab_section="Lab2",
                is_active=True,
                auto_expire=False,
                expired_by_admin=False,
                status=AssignmentStatus.Accepted
            ),
            TAAssignment(
                student_id=5,
                course_id=7,
                scheduler_id=3,
                admin_id=4,
                staff_email="student103@example.com",
                assignment_start_date=date(2025, 9, 1),
                assignment_end_date=date(2025, 12, 15),
                lab_section="Lab1",
                is_active=True,
                auto_expire=False,
                expired_by_admin=False,
                status=AssignmentStatus.Accepted
            ),
        ]
        db.session.add_all(ta_assignments)
        db.session.commit()

        # 6. Insert student_application_questions
        student_app_questions_data = [
            ('Student ID:', 'text', False, 1, None),
            ('Employee ID:', 'text', False, 2, None),
            ('Degree Program', 'text', True, 3, None),
            ('Degree currently in progress', 'radio', True, 4, 'BSc or BA, MSc, PhD, Other'),
            ('Year of Degree start?', 'number', True, 5, None),
            ('What is your home faculty?', 'radio', True, 6, 'Faculty of Science, Faculty of Arts, School of Engineering, Other'),
            ('Which position are you applying for?', 'radio', True, 7, "Undergraduate Teaching Assistant (BA, BSc, etc.), Graduate Teaching Assistant 2 (Master's student), Graduate Teaching Assistant 1 (PhD. student)"),
            ('Have you applied, or accepted offers, for other student position?\n(i.e. Co-Op, Research Assistant, SL leader, Student Learning Hub Tutor, Workstudy, etc.)', 'radio', True, 8, 'Yes, No'),
            ('Please indicate the expected average number of hours per week you will be working ', 'radio', False, 9, '4-6 hours on average per week, 6-8 hours on average per week, 8-10 hours on average per week, 10-12 hours on average per week, 12 hours on average per week'),
            ('Are you a Canadian citizen or permanent resident?', 'radio', True, 10, 'Yes - Canadian Citizen, Yes - Permanent Resident, No - International Student'),
            ('Will you be residing in Kelowna during the terms in which you are applying for a TAship?', 'radio', True, 11, 'Yes, No'),
            ('If you are a graduate student, please list your graduate supervisor.', 'text', False, 12, None),
            ('Will you be enrolled as a full time student in the terms you are applying for?', 'radio', True, 13, 'Yes, No'),
            ('Have you been a TA in our department before?', 'radio', True, 14, 'Yes, No'),
        ]
        student_app_questions = [
            StudentApplicationQuestion(
                question_text=q[0],
                question_type=q[1],
                is_required=q[2],
                order_index=q[3],
                choices=q[4],
            ) for q in student_app_questions_data
        ]
        db.session.add_all(student_app_questions)
        db.session.commit()

        # 7. Insert instructor_review_questions
        instr_review_questions_data = [
            ('The TA met their responsibilities in a timely manner.', 'radio', True, 1, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
            ('The TA demonstrated a strong understanding of the course material.', 'radio', True, 2, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
            ('The TA communicated professionally with both students and instructors.', 'radio', True, 3, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
            ('I would recommend this TA for future appointments.', 'radio', True, 4, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
            ('The TA handled student interactions appropriately.', 'radio', True, 5, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
        ]
        instr_review_questions = [
            InstructorReviewQuestion(
                question_text=q[0],
                question_type=q[1],
                is_required=q[2],
                order_index=q[3],
                choices=q[4],
            ) for q in instr_review_questions_data
        ]
        db.session.add_all(instr_review_questions)
        db.session.commit()

        reviews = [
            TAReview(
                student_id=1,
                course_id=1,
                ta_assignment_id=1,
                reviewer_id=2,
                action="",
                content="Great performance throughout the semester.",
                review_date=datetime.now(timezone.utc),
                rating=5,
                review_details={
                    "timeliness": "Strongly Agree",
                    "understanding": "Agree",
                    "communication": "Neutral",
                    "recommendation": "Strongly Agree",
                    "interaction": "Agree"
                },
                created_at=datetime.now(timezone.utc)
            ),
            TAReview(
                student_id=1,
                course_id=2,
                ta_assignment_id=2,
                reviewer_id=2,
                action="",
                content="Student needs to improve grading speed.",
                review_date=datetime.now(timezone.utc),
                rating=3,
                review_details={
                    "timeliness": "Neutral",
                    "understanding": "Neutral",
                    "communication": "Disagree",
                    "recommendation": "Neutral",
                    "interaction": "Disagree"
                },
                created_at=datetime.now(timezone.utc)
            ),
        ]
        db.session.add_all(reviews)
        db.session.commit()

        dates = [
            Date(
                name="Winter T1 2025",
                session="Winter",
                term="T1",
                year=2025,
                academic_start=date(2025, 9, 1),
                academic_end=date(2025, 12, 15),
                application_start=date(2025, 7, 1),
                application_end=date(2025, 8, 15),
                coordinator_id=3
            ),
            Date(
                name="Winter T2 2026",
                session="Winter",
                term="T2",
                year=2026,
                academic_start=date(2026, 1, 5),
                academic_end=date(2026, 4, 20),
                application_start=date(2025, 11, 1),
                application_end=date(2025, 12, 15),
                coordinator_id=3
            ),
        ]
        db.session.add_all(dates)
        db.session.commit()

        profile = [
            StudentProfile(
            user_id=5,
            name = "Student Two",
            student_number = "87654321",
            year_of_study = "4th Year",
            program = "Mathematics",
            degree = "Bachelor's",
            faculty = "Faculty of Science", 
            availability = {"friday_10:00 AM": True, "monday_10:00 AM": True, "tuesday_11:00 AM": True, "thursday_11:00 AM": True, "wednesday_10:00 AM": True}
            )
        ]
        db.session.add_all(profile)
        db.session.commit()

        from app.models import Notification  # make sure the model exists

        messages = [
            "Welcome to the UBC TA Portal! Your account was created successfully.",
            "Check your dashboard for any new TA requests/applications.",
            "Need help? Visit the Help page or contact an admin."
        ]

        all_users = db.session.query(User).all()
        for u in all_users:
            for msg in messages:
                db.session.add(Notification(user_id=u.id, message=msg))

        db.session.commit()
        print(f"Created {len(messages)} notifications for {len(all_users)} users.")

        print("Seeding completed successfully.")
    except Exception as e:
        db.session.rollback()
        print(f"Error during seeding: {e}")
    finally:
        db.session.close()
