# app/backend/tests/test_models.py

import pytest
from datetime import date, time

from app.extensions import db
from app.models import (
    DayOfWeek,
    TARequestStatus,
    ApplicationStatus,
    AssignmentStatus,
    QuestionType,
    ExportType,
    ActionType,
    User,
    Role,
    UserRole,
    StudentProfile,
    Notification,
    Term,
    Course,
    CourseSchedule,
    LabSchedule,
    TARequest,
    InstructorRequestQuestion,
    InstructorRequestResponse,
    TAApplication,
    TAAssignment,
    StudentAvailability,
    StudentDepartmentPreference,
    ExportLog,
    AuditLog,
    Date as DateModel,
)


def test_enum_definitions():
    assert TARequestStatus.Filled.value == "Filled"
    assert ApplicationStatus.Hired.value == "Hired"
    assert AssignmentStatus.Declined.value == "Declined"
    assert QuestionType.checkbox.value == "checkbox"
    assert ExportType.PDF.value == "PDF"
    assert ActionType.UPDATE_ACCOUNT.value == "Account Updated"


def test_student_profile_json_fields(db_session, sample_users):
    """StudentProfile JSON columns round-trip as dicts."""
    user = sample_users['student']
    prof = StudentProfile(
        user_id=user.id,
        ta_experience={"courses": ["A"]},
        skill={"lang": ["Python"]},
        course_pref={"first": "A", "second": "B", "third": "C"},
        application_info={"hours": 5},
        availability={"monday": True}
    )
    db_session.add(prof)
    db_session.flush()

    p = StudentProfile.query.get(prof.id)
    assert isinstance(p.ta_experience, dict)
    assert p.ta_experience["courses"] == ["A"]
    assert isinstance(p.skill, dict)
    assert "Python" in p.skill["lang"]


def test_notification_and_user_relation(db_session, sample_users):
    user = sample_users['student']
    note = Notification(user_id=user.id, message="Hi", url="/x")
    db_session.add(note)
    db_session.flush()

    u = User.query.get(user.id)
    assert any(n.message == "Hi" for n in u.notifications)


def test_term_roundtrip(db_session):
    term = Term(code="T1", name="TestTerm", start_date=date(2025,2,1), end_date=date(2025,3,1), is_active=False)
    db_session.add(term)
    db_session.flush()

    t = Term.query.get("T1")
    assert t.name == "TestTerm"
    assert t.is_active is False


def test_course_and_schedules(db_session, sample_users):
    instr = sample_users['instructor']
    term = Term(code="X1", name="Xterm", start_date=date(2025,6,1), end_date=date(2025,8,1))
    db_session.add(term); db_session.flush()

    course = Course(course_code="C1", title="T", section="001", term="X1", instructor_id=instr.id, is_active=True)
    db_session.add(course); db_session.flush()

    cs = CourseSchedule(course_id=course.id, day_of_week=DayOfWeek.Friday, start_time=time(8,0), end_time=time(9,0))
    ls = LabSchedule(course_id=course.id, section="L1", day_of_week=DayOfWeek.Monday, start_time=time(10,0), end_time=time(11,0), term_code="X1")
    db_session.add_all([cs, ls]); db_session.flush()

    c = Course.query.get(course.id)
    assert any(s.day_of_week == DayOfWeek.Friday for s in c.schedules)
    assert any(l.section == "L1" for l in c.lab_schedules)


def test_ta_request_and_responses(db_session, sample_users):
    instr = sample_users['instructor']
    term = Term(code="Y1", name="Yterm", start_date=date(2025,4,1), end_date=date(2025,5,1))
    db_session.add(term); db_session.flush()

    course = Course(course_code="C2", title="U", section="002", term="Y1", instructor_id=instr.id, is_active=True)
    db_session.add(course); db_session.flush()

    req = TARequest(instructor_id=instr.id, course_id=course.id)
    db_session.add(req); db_session.flush()

    q = InstructorRequestQuestion(question_text="Q?", question_type=QuestionType.text, order_index=1)
    db_session.add(q); db_session.flush()

    resp = InstructorRequestResponse(request_id=req.id, r_question_id=q.id, r_responses_details={"a":1})
    db_session.add(resp); db_session.flush()

    r = TARequest.query.get(req.id)
    assert any(rr.id == resp.id for rr in r.request_responses)


def test_ta_application_and_assignment(db_session, sample_users):
    student = sample_users['student']
    instr   = sample_users['instructor']
    term = Term(code="Z1", name="Zterm", start_date=date(2025,9,1), end_date=date(2025,10,1))
    db_session.add(term); db_session.flush()

    course = Course(course_code="C3", title="V", section="003", term="Z1", instructor_id=instr.id, is_active=True)
    db_session.add(course); db_session.flush()

    appn = TAApplication(student_id=student.id, course_id=course.id, status=ApplicationStatus.Pending)
    db_session.add(appn); db_session.flush()
    assign = TAAssignment(
        student_id=student.id, course_id=course.id,
        scheduler_id=instr.id, admin_id=instr.id,
        staff_email="s@e", assignment_start_date=date(2025,9,5), assignment_end_date=date(2025,9,10)
    )
    db_session.add(assign); db_session.flush()

    a = TAApplication.query.get(appn.id)
    t = TAAssignment.query.get(assign.id)
    assert a.student_id == student.id
    assert t.staff_email == "s@e"


def test_student_availability_and_department_pref(db_session, sample_users):
    student = sample_users['student']
    sa = StudentAvailability(user_id=student.id, day_of_week=DayOfWeek.Saturday, start_time=time(7,0), end_time=time(8,0))
    dp = StudentDepartmentPreference(student_id=student.id, department_code="ENG", rank=2)
    db_session.add_all([sa, dp]); db_session.flush()

    u = User.query.get(student.id)
    assert any(s.day_of_week == DayOfWeek.Saturday for s in u.student_availability)
    assert any(d.department_code == "ENG" for d in u.department_preferences)


def test_exportlog_and_auditlog_and_userrole(db_session, sample_users):
    admin = sample_users['instructor']
    elog = ExportLog(export_type=ExportType.CSV, file_data=b"123", generated_by=admin.id)
    alog = AuditLog(user_id=admin.id, action_type=ActionType.LOGIN, description="desc")
    db_session.add_all([elog, alog]); db_session.flush()

    e = ExportLog.query.get(elog.id)
    a = AuditLog.query.get(alog.id)
    assert e.export_type == ExportType.CSV
    assert a.action_type == ActionType.LOGIN

    # test join table UserRole and backref
    role = Role(name="Tester")
    db_session.add(role); db_session.flush()
    ur = UserRole(user_id=admin.id, role_id=role.id)
    db_session.add(ur); db_session.flush()

    u = User.query.get(admin.id)
    assert any(r.name == "Tester" for r in u.roles)


@pytest.mark.parametrize("year,session,term_code", [
    (2025, "A", "T1"),
    (2026, "B", "T2"),
])
def test_date_model_roundtrip(db_session, sample_users, year, session, term_code):
    """
    Test DateModel roundtrip for multiple param combos.
    """
    coord = sample_users['instructor']
    dt = DateModel(
        name="DateX", session=session, year=year, term=term_code,
        academic_start=date(year,1,1), academic_end=date(year,1,2),
        application_start=date(year,1,3), application_end=date(year,1,4),
        ta_request_start=date(year,1,5), ta_request_end=date(year,1,6),
        coordinator_id=coord.id
    )
    db_session.add(dt); db_session.flush()

    d = DateModel.query.get(dt.id)
    assert d.name == "DateX"
    assert d.year == year
    assert d.session == session
    assert d.coordinator_id == coord.id
