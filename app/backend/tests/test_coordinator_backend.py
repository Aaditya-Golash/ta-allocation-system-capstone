import pytest
from datetime import date
from app import create_app, db
from app.models import User, Role, Term, Course

@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.create_all()

        instructor_role = Role(role_name="Instructor")
        db.session.add(instructor_role)

        instructor = User(
            id=999,
            firstname="Prof",
            lastname="X",
            email="xmen@ubc.ca",
            password_hash="hashedpass"
        )
        db.session.add(instructor)
        db.session.commit()

        instructor.roles.append(instructor_role)
        db.session.commit()

    return app.test_client(), app

def test_add_term(client):
    test_client, app = client
    with app.app_context():
        term = Term(
            code='2030W1',
            name='Winter 2030',
            start_date=date(2030, 1, 10),
            end_date=date(2030, 4, 30),
            is_active=True
        )
        db.session.add(term)
        db.session.commit()

        term_in_db = Term.query.get('2030W1')
        assert term_in_db is not None
        assert term_in_db.name == 'Winter 2030'

def test_add_course(client):
    test_client, app = client
    with app.app_context():
        term = Term(
            code='2040W1',
            name='Winter 2040',
            start_date=date(2040, 1, 1),
            end_date=date(2040, 4, 1)
        )
        db.session.add(term)
        db.session.commit()

    response = test_client.post('/coordinator/manage-course', data={
        'action': 'add_course',
        'course_code': 'COSC500',
        'course_title': 'Deep Learning',
        'course_term': '2040W1',
        'course_section': '001',
        'course_category': 'AI',
        'instructor_id': 999
    }, follow_redirects=True)

    assert b"Course COSC500 added successfully" in response.data
    with app.app_context():
        db.session.add(term)
        db.session.commit()

        assert Course.query.filter_by(course_code='COSC500').first() is not None
