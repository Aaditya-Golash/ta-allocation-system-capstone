from sqlalchemy.orm import Session
from app.models import SessionLocal, Role, User, UserRole, Course, InstructorRequestQuestion, StudentApplicationQuestion, InstructorReviewQuestion

def seed():
    session = SessionLocal()

    try:

        roles = [
            Role(role_name='student'),
            Role(role_name='instructor'),
            Role(role_name='scheduler'),
            Role(role_name='admin'),
        ]
        session.add_all(roles)
        session.commit()  # Commit so roles get IDs assigned

        # 2. Insert users
        users = [
            User(cwl='student1', email='abc@gmail.com', firstname='Student', lastname='One', password_hash='dummyhash1', profile_picture_url=None),
            User(cwl='instructor1', email='def@gmail.com', firstname='Instructor', lastname='One', password_hash='dummyhash2', profile_picture_url=None),
            User(cwl='scheduler1', email='ghi@gmail.com', firstname='Scheduler', lastname='One', password_hash='dummyhash3', profile_picture_url=None),
            User(cwl='admin1', email='jkl@gmail.com', firstname='Admin', lastname='One', password_hash='dummyhash4', profile_picture_url=None),
        ]
        session.add_all(users)
        session.commit()

        # Map role_name -> role_id
        role_map = {role.role_name: role.id for role in session.query(Role).all()}

        # Map users
        users = session.query(User).all()

        # Create UserRole entries
        user_roles = [
            UserRole(user_id=users[0].id, role_id=role_map['student']),
            UserRole(user_id=users[1].id, role_id=role_map['instructor']),
            UserRole(user_id=users[2].id, role_id=role_map['scheduler']),
            UserRole(user_id=users[3].id, role_id=role_map['admin']),
        ]
        session.add_all(user_roles)
        session.commit()

        # 4. Insert courses
        courses = [
            Course(course_code='COSC101', title='Intro to Programming', term='2025F', instructor_id=users[1].id, category='Computer Science'),
            Course(course_code='COSC222', title='Data Structures', term='2025F', instructor_id=users[1].id, category='Computer Science'),
            Course(course_code='COSC304', title='Intro to Databases', term='2025F', instructor_id=users[1].id, category='Computer Science'),
        ]
        session.add_all(courses)
        session.commit()

        # 5. Insert instructor_request_questions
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
        instr_questions = [
            InstructorRequestQuestion(
                question_text=q[0],
                question_type=q[1],
                is_required=q[2],
                order_index=q[3],
                choices=q[4],
            ) for q in instr_questions_data
        ]
        session.add_all(instr_questions)
        session.commit()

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
        session.add_all(student_app_questions)
        session.commit()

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
        session.add_all(instr_review_questions)
        session.commit()
        print("Seeding completed successfully.")
    except Exception as e:
        session.rollback()
        print(f"Error during seeding: {e}")
    finally:
        session.close()
