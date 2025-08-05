# app/backend/tests/test_coordinator_missing.py

import io
import pandas as pd
import pytest
from datetime import date
from flask import url_for, current_app

from app.models import (
    Date, Term, Course, LabSchedule, TARequest, TAApplication, TAAssignment,
    InstructorRequestResponse, UserRole, User, Role, ApplicationStatus,
    AssignmentStatus, DayOfWeek
)
from app.extensions import db

# ----------------------------------------------------------------------
# Fixtures
# ----------------------------------------------------------------------
@pytest.fixture
def auth(client, login_helper, sample_users):
    """
    Log in as the TA Coordinator so we can hit coordinator-only endpoints.
    """
    coord = sample_users['coordinator']
    resp = login_helper(coord.email, 'dummyhash3')
    assert resp.status_code in (200, 302)
    return client


# ───────── Dates management ──────────────────────────────────────────
def test_set_dates_page_loads(auth):
    rv = auth.get(url_for('ta_coordinator.set_dates'))
    assert rv.status_code == 200
    assert '<form' in rv.get_data(as_text=True)


# def test_coordinator_term_dates_success(auth):
#     """
#     POSTing a valid Date.id should flash “Term dates updated successfully”.
#     """
#     d = Date(
#         name='W1', session='W1', year=2025, term='2025W1',
#         academic_start=date.today(), academic_end=date.today(),
#         application_start=date.today(), application_end=date.today(),
#         ta_request_start=date.today(), ta_request_end=date.today(),
#         coordinator_id=None, is_active=False
#     )
#     db.session.add(d)
#     db.session.commit()

#     rv = auth.post(
#         url_for('ta_coordinator.coordinator_term_dates'),
#         data={'term_id': str(d.id)},
#         follow_redirects=True
#     )
#     assert rv.status_code == 200
#     assert 'term dates updated successfully' in rv.get_data(as_text=True).lower()


# def test_coordinator_manage_term_toggle(auth):
#     """
#     Toggling an existing Term.code should flash a success message.
#     """
#     t = Term(
#         code='ZZZZ99', name='Xterm',
#         start_date=date.today(), end_date=date.today(),
#         is_active=False
#     )
#     db.session.add(t)
#     db.session.commit()

#     rv = auth.post(
#         url_for('ta_coordinator.coordinator_manage_term'),
#         data={'term_id': t.code},
#         follow_redirects=True
#     )
#     assert rv.status_code == 200
#     assert 'successfully' in rv.get_data(as_text=True).lower()


# ───────── Upload & Preview ──────────────────────────────────────────
def test_coordinator_upload_get(auth):
    rv = auth.get(url_for('ta_coordinator.coordinator_upload'))
    assert rv.status_code == 200
    assert 'upload' in rv.get_data(as_text=True).lower()


@pytest.mark.parametrize('file_field,expected', [
    ({}, 'No file found'),
    ({'file': (io.BytesIO(b''), '')}, 'No file selected'),
])
def test_upload_courses_no_file_or_empty(auth, file_field, expected):
    data = {'term_id': '2025W1'}
    data.update(file_field)
    rv = auth.post(
        url_for('ta_coordinator.upload_courses'),
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )
    assert expected.lower() in rv.get_data(as_text=True).lower()


def test_upload_courses_invalid_term(auth):
    csv = io.BytesIO(b'foo')
    rv = auth.post(
        url_for('ta_coordinator.upload_courses'),
        data={'file': (csv, 'data.csv')},
        content_type='multipart/form-data',
        follow_redirects=True
    )
    assert 'must select a term' in rv.get_data(as_text=True).lower()




def test_preview_upload_no_session(auth):
    with auth.session_transaction() as sess:
        sess.pop('temp_filename', None)
    rv = auth.get(
        url_for('ta_coordinator.preview_upload'),
        follow_redirects=True
    )
    assert 'no file is currently being processed' in rv.get_data(as_text=True).lower()


def test_preview_upload_missing_file(auth, tmp_path):
    with auth.session_transaction() as sess:
        sess['temp_filename'] = 'missing.csv'
    current_app.config['UPLOAD_FOLDER'] = str(tmp_path)

    rv = auth.get(
        url_for('ta_coordinator.preview_upload'),
        follow_redirects=True
    )
    assert 'temporary file was not found' in rv.get_data(as_text=True).lower()


def test_preview_upload_invalid_csv(auth, tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_bytes(b"foo,bar\n1,2\n")
    with auth.session_transaction() as sess:
        sess['temp_filename'] = bad.name
        sess['term_id'] = '2025W1'
    current_app.config['UPLOAD_FOLDER'] = str(tmp_path)

    rv = auth.get(
        url_for('ta_coordinator.preview_upload'),
        follow_redirects=True
    )
    assert 'missing one or more required columns' in rv.get_data(as_text=True).lower()


def test_preview_upload_success(auth, tmp_path):
    df = pd.DataFrame({
        'Discipline': ['COSC'],
        'Course Code': ['101'],
        'Section Code': ['001'],
        'Course Title': ['Test']
    })
    good = tmp_path / "good.csv"
    df.to_csv(good, index=False)

    term = Term(
        code='TVB456', name='TVB',
        start_date=date.today(), end_date=date.today(),
        is_active=True
    )
    db.session.add(term)
    db.session.commit()

    with auth.session_transaction() as sess:
        sess['temp_filename'] = good.name
        sess['term_id'] = term.code
    current_app.config['UPLOAD_FOLDER'] = str(tmp_path)

    rv = auth.get(url_for('ta_coordinator.preview_upload'))
    text = rv.get_data(as_text=True)
    assert 'Course Title' in text and 'Test' in text


def test_commit_file_no_session(auth):
    with auth.session_transaction() as sess:
        sess.pop('temp_filename', None)
    rv = auth.post(
        url_for('ta_coordinator.commit_file'),
        follow_redirects=True
    )
    assert 'session has expired' in rv.get_data(as_text=True).lower()


def test_commit_file_success(auth, tmp_path, sample_course):
    tmpf = tmp_path / "tmp.csv"
    tmpf.write_text("Discipline,Course Code,Section Code\nCOSC,999,001")
    with auth.session_transaction() as sess:
        sess['temp_filename'] = tmpf.name
        sess['term_id'] = sample_course['course'].term
    current_app.config['UPLOAD_FOLDER'] = str(tmp_path)

    rv = auth.post(
        url_for('ta_coordinator.commit_file'),
        follow_redirects=True
    )
    assert 'csv data successfully processed' in rv.get_data(as_text=True).lower()


# ───────── Assignment & Requests ─────────────────────────────────────
def test_view_assignment_404(auth):
    rv = auth.get(url_for('ta_coordinator.view_assignment', course_id=9999))
    assert rv.status_code == 404





def test_request_details_and_edit(auth, sample_ta_request, sample_course):
    cid = sample_course['course'].id
    rv = auth.get(url_for('ta_coordinator.request_details', course_id=cid))
    assert rv.status_code == 200

    rv2 = auth.get(url_for('ta_coordinator.edit_request', course_id=cid))
    assert rv2.status_code == 200

    post_data = {
        'numTAs': '2', 'minGPA': '3.0', 'minGrade': 'A-',
        'howRecent': '1', 'academicLevel': '3',
        'hasTaDBefore': 'on', 'minRating': '4',
        'preferredRoles': ['Grading']
    }
    rv3 = auth.post(
        url_for('ta_coordinator.edit_request', course_id=cid),
        data=post_data,
        follow_redirects=False
    )
    assert rv3.status_code == 302


def test_view_application_and_delete(auth, sample_ta_application):
    aid = sample_ta_application.id
    rv1 = auth.get(url_for('ta_coordinator.view_application', application_id=aid))
    assert rv1.status_code == 200

    rv2 = auth.post(
        url_for('ta_coordinator.delete_application', application_id=aid),
        follow_redirects=False
    )
    assert rv2.status_code == 302


def test_delete_full_request(auth, sample_course, sample_ta_request,
                             sample_ta_application, sample_ta_assignment):
    cid = sample_course['course'].id
    rv = auth.post(
        url_for('ta_coordinator.delete_full_request', course_id=cid),
        follow_redirects=False
    )
    assert rv.status_code == 302


# ───────── Issue Board & Selection ──────────────────────────────────
def test_issue_board(auth):
    rv = auth.get(url_for('ta_coordinator.issue_board'))
    assert rv.status_code == 200



# ───────── Utilities & JSON Endpoints ─────────────────────────────────
def test_display_year():
    from app.backend.blueprints.taCoordinators.coordinator import display_year
    assert display_year(1) == "1st"
    assert display_year(2) == "2nd"
    assert display_year(3) == "3rd"
    assert display_year(4) == "4th"
    assert display_year(6) == "Master's"
    assert display_year(7) == "PhD"


# def test_schedule_and_applicant_json(auth, sample_course, sample_lab_schedules):
#     cid = sample_course['course'].id
#     rv = auth.get(url_for('ta_coordinator.schedule', course_id=cid))
#     assert rv.status_code == 200

#     user = sample_lab_schedules[0].course.coordinator
#     rv_json = auth.get(url_for('ta_coordinator.applicant_info', user_id=user.id))
#     js = rv_json.get_json()
#     assert js['id'] == user.id and 'name' in js


# def test_save_schedule_and_applicant_info_details(auth, sample_course, sample_lab_schedules):
#     cid = sample_course['course'].id
#     payload = [{
#         'student_id': str(sample_lab_schedules[0].course.coordinator.id),
#         'day': '0',
#         'hour': '9'
#     }]
#     rv = auth.post(
#         url_for('ta_coordinator.save_schedule', course_id=cid),
#         json=payload
#     )
#     data = rv.get_json()
#     assert data.get('success') is True

#     user = sample_lab_schedules[0].course.coordinator
#     rv2 = auth.get(url_for('ta_coordinator.applicant_info_details', user_id=user.id))
#     det = rv2.get_json()
#     assert det['id'] == user.id and 'firstname' in det and 'profile_picture' in det



def test_deactivate_and_activate_request(auth, sample_course, sample_ta_request):
    cid = sample_course['course'].id
    rv1 = auth.post(
        url_for('ta_coordinator.deactivate_request', course_id=cid),
        follow_redirects=False
    )
    assert rv1.status_code == 302

    rv2 = auth.post(
        url_for('ta_coordinator.activate_request', course_id=cid),
        follow_redirects=False
    )
    assert rv2.status_code == 302




def test_terms_courses(auth, sample_roles, sample_course):
    rv = auth.get(url_for('ta_coordinator.terms_courses'))
    assert rv.status_code == 200
    assert sample_course['course'].term in rv.get_data(as_text=True)


