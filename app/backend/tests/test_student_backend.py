import pytest
from app.models import Course, TARequest, InstructorRequestResponse, TARequestStatus, TAApplication, StudentSchedule

def test_view_position_loads_request_details(client, db_session, sample_users):

    student = sample_users['student']
    instructor = sample_users['instructor']

    course = Course(course_code='COSC101', title='I like cats', instructor_id=instructor.id, section='001', is_active=True)
    db_session.add(course)
    db_session.commit()

    ta_request = TARequest(course_id=course.id, instructor_id=instructor.id)
    db_session.add(ta_request)
    db_session.commit()

    response_data = {
        "num_tas": "2",
        "min_grade": "B+",
        "academic_level": "Year 3",
        "has_tad_before": "Yes",
        "preferred_students": "None",
        "how_recent": "Within 1 year",
        "min_rating": "4.0",
        "must_have_taken": "Yes"
    }

    response_record = InstructorRequestResponse(
        request_id=ta_request.id,
        r_question_id=1,
        r_responses_details=response_data
    )
    db_session.add(response_record)
    db_session.commit()

    client.post('/login', data={'email': student.email, 'password': 'dummyhash1'}, follow_redirects=True)

    resp = client.get(f'/students/position/{course.id}')
    assert resp.status_code == 200

    assert b"B+" in resp.data
    assert b"Year 3" in resp.data
    assert b"Within 1 year" in resp.data
    assert b"4.0" in resp.data
    assert b"Yes" in resp.data


def test_withdraw_application_removes_entry(client, db_session, sample_users):
    from app.models import TAApplication, Course

    student = sample_users['student']
    instructor = sample_users['instructor']

    course = Course(course_code='COSC202', title='Systems', instructor_id=instructor.id, section='001', is_active=True)
    db_session.add(course)
    db_session.commit()

    app = TAApplication(student_id=student.id, course_id=course.id, status='Pending')
    db_session.add(app)
    db_session.commit()

    client.post('/login', data={'email': student.email, 'password': 'dummyhash1'}, follow_redirects=True)

    response = client.post(f"/students/withdraw/{app.id}", follow_redirects=True)
    assert response.status_code == 200
    assert not TAApplication.query.filter_by(id=app.id).first()


# def test_student_dashboard_lists_courses(client, db_session, sample_users):
#     from app.models import Course

#     instructor = sample_users['instructor']
#     course = Course(course_code="COSC200", title="Data Structures", instructor_id=instructor.id, section='001', is_active=True)
#     course_2 = Course(course_code="COSC499", title="Capstone", instructor_id=instructor.id, section='001', is_active=True)
#     course_3 = Course(course_code="COSC421", title="Network Science", instructor_id=instructor.id, section='001', is_active=True)
#     db_session.add_all([course, course_2, course_3])
#     db_session.flush()

#     request = TARequest(instructor_id=instructor.id, course_id=course.id)
#     request_2 = TARequest(instructor_id=instructor.id, course_id=course_3.id, status=TARequestStatus.Filled, is_active=True)
#     db_session.add_all([request, request_2])
#     db_session.commit()

#     student = sample_users['student']
#     client.post('/login', data={'email': student.email, 'password': 'dummyhash1'}, follow_redirects=True)

#     response = client.get("/students/dashboard")
#     print(response.data)
#     assert response.status_code == 200
#     assert b"COSC200" in response.data
#     assert b"Data Structures" in response.data
#     assert b"COSC499" not in response.data  # without request
#     assert b"Capstone" not in response.data
#     assert b"COSC421" not in response.data  # position is filled
#     assert b"Network Science" not in response.data


def test_student_candidate_home_one_application(client, sample_users, sample_ta_application):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'},
        follow_redirects=True
    )

    response = client.get("/students/home")
    instructor = sample_users['instructor']
    expected_name = f"{instructor.firstname} {instructor.lastname}".encode()
    assert response.status_code == 200
    assert b"COSC499" in response.data
    assert b"Capstone" in response.data
    assert b"Pending" in response.data
    assert expected_name in response.data


def test_student_candidate_home_multiple_applications(client, db_session, sample_users, sample_course, sample_ta_application):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'},
        follow_redirects=True
    )

    course_2 = sample_course['course_2']
    application = TAApplication(
        student_id=sample_users['student'].id,
        course_id=course_2.id,
        status="Pending",
        is_active=True
    )
    db_session.add(application)
    db_session.commit()

    response = client.get("/students/home")
    assert response.status_code == 200
    assert b"COSC499" in response.data
    assert b"Capstone" in response.data
    assert b"COSC328" in response.data
    assert b"Computer Network" in response.data
    assert b"Pending" in response.data
    assert b"Pending" in response.data


def test_student_candidate_home_accepted_offer(client, sample_users, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    assignment = sample_ta_assignment

    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.post(f"/students/accept-offer/{assignment.id}", follow_redirects=True)

    assert response.status_code == 200
    assert b"COSC499" in response.data
    assert b"Capstone" in response.data
    assert b"Lab1" in response.data
    assert b"Accepted" in response.data


def test_student_candidate_home_declined_offer(client, sample_users, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    assignment = sample_ta_assignment

    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.post(f"/students/decline-offer/{assignment.id}", follow_redirects=True)

    assert response.status_code == 200
    assert b"COSC499" in response.data
    assert b"Capstone" in response.data
    assert b"Lab1" in response.data
    assert b"Declined" in response.data


def test_student_candidate_home_accepted_offer_availability_change(client, sample_users, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'},
        follow_redirects=True
    )
    assignment = sample_ta_assignment
    response = client.post(f"/students/accept-offer/{assignment.id}", follow_redirects=True)
    availability = StudentSchedule.query.filter_by(student_id=student.id)
    assert availability.count() == 1


def test_student_candidate_home_declined_offer_availability_change(client, sample_users, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'},
        follow_redirects=True
    )
    assignment = sample_ta_assignment
    response = client.post(f"/students/decline-offer/{assignment.id}", follow_redirects=True)
    availability = StudentSchedule.query.filter_by(student_id=student.id)
    assert availability.count() == 1