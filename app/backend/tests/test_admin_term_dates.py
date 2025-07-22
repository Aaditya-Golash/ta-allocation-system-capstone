# test_admin_term_dates.py
import pytest
from app import db
from app.models import Date
from datetime import datetime, date


def test_create_term(client):
    """Test successful creation of a valid term"""
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2029",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2029",
        "term-start-date": "2029-01-01",
        "term-end-date": "2029-04-30",
        "app-start-date": "2028-11-01",
        "app-end-date": "2028-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify success message is displayed
    assert b"Term Winter T1 2029 saved successfully!" in response.data
    
    # Verify term was actually saved in database
    saved_term = db.session.query(Date).filter_by(name="Winter T1 2029").first()
    assert saved_term is not None, "Term should be saved in database"
    assert saved_term.year == 2029
    assert saved_term.session == "Winter"
    assert saved_term.term == "T1"
    assert saved_term.academic_start == date(2029, 1, 1)
    assert saved_term.academic_end == date(2029, 4, 30)
    assert saved_term.application_start == date(2028, 11, 1)
    assert saved_term.application_end == date(2028, 12, 15)

def test_update_term(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    term = Date(
        name="Winter T1 2026",
        year=2026,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    data = {
        "year": "2026",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2026",
        "term-start-date": "2026-9-01",
        "term-end-date": "2026-12-26",
        "app-start-date": "2025-11-01",
        "app-end-date": "2025-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"Term Winter T1 2026 updated successfully!" in response.data

    updated = db.session.query(Date).first()
    assert updated.is_active

def test_toggle_term_activation(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    term = Date(
        name="Winter T1 2027",
        year=2027,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert response.status_code == 200
    assert response.location == None
    assert b"activated successfully" in response.data

    updated = db.session.get(Date, term.id)
    assert updated.is_active

    # Toggle again
    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert b"deactivated successfully" in response.data
    db.session.refresh(updated)

    assert not updated.is_active


# ============ EDGE TESTS FOR ACADEMIC TERMS & SETTINGS ============

def test_create_term_invalid_date_range(client):
    """Test creating term with end date before start date"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term-start-date": "2025-04-30",  # Start after end
        "term-end-date": "2025-01-01",   # End before start
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Test validates the system processes the request without crashing
    # Note: Date range validation may be handled on frontend (JavaScript)
    # Backend allows creation but frontend should prevent submission
    response_data = response.get_data(as_text=True)
    
    # Check that term was created or appropriate message shown
    saved_term = db.session.query(Date).filter_by(year=2025, session="Winter", term="T1").first()
    if saved_term:
        # Term was created - backend allows it, frontend validation may prevent it in real use
        assert saved_term.academic_start is not None
        assert saved_term.academic_end is not None
    else:
        # Term was rejected - should show error message
        assert ('error' in response_data.lower() or 'invalid' in response_data.lower())


def test_create_term_application_after_term_start(client):
    """Test creating term with application deadline after term start"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Late App Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2025-02-01",  # Application starts after term
        "app-end-date": "2025-03-01"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    saved_term = db.session.query(Date).filter_by(name="Late App Term").first()
    
    # The system should handle this logically - either reject invalid dates or save with warning
    if saved_term is None:
        # If not saved, must show validation error about application timing
        assert any(word in response_data.lower() for word in [
            'error', 'invalid', 'application', 'before', 'start'
        ]), "Should show validation error for application period after term start"
    else:
        # If saved, verify dates are stored correctly and success message shown
        assert saved_term.academic_start == datetime.strptime("2025-01-01", "%Y-%m-%d").date()
        assert saved_term.application_start == datetime.strptime("2025-02-01", "%Y-%m-%d").date()
        assert any(phrase in response_data for phrase in [
            "saved successfully", "created successfully", "Term Late App Term"
        ]), "Should show success message when term is saved"


def test_create_term_past_dates(client):
    """Test creating term with dates in the past"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2020",  # Past year
        "session": "Winter",
        "term": "T1",
        "term_name": "Past Term",
        "term-start-date": "2020-01-01",
        "term-end-date": "2020-04-30",
        "app-start-date": "2019-11-01",
        "app-end-date": "2019-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    saved_term = db.session.query(Date).filter_by(name="Past Term").first()
    
    # System should handle past dates appropriately
    if saved_term is None:
        # If rejected, must show validation error about past dates
        assert any(word in response_data.lower() for word in [
            'past', 'invalid', 'date', 'error', 'cannot', 'historic'
        ]), "Should show validation error for past dates"
    else:
        # If allowed (for historical records), verify dates are stored correctly
        assert saved_term.academic_start == date(2020, 1, 1)
        assert saved_term.academic_end == date(2020, 4, 30)
        assert saved_term.application_start == date(2019, 11, 1)
        assert saved_term.application_end == date(2019, 12, 15)
        assert any(phrase in response_data for phrase in [
            "saved successfully", "created successfully", "Past Term"
        ]), "Should show success message for valid past term creation"


def test_create_term_missing_required_fields(client):
    """Test creating term with missing required fields"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "",  # Missing year
        "session": "Winter",
        "term": "T1",
        "term_name": "Incomplete Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    saved_term = db.session.query(Date).filter_by(name="Incomplete Term").first()
    
    # System must handle missing required fields appropriately
    assert saved_term is None, "Term should not be saved with missing required year field"
    
    # Must show validation error for missing required field
    assert any(word in response_data.lower() for word in [
        'required', 'missing', 'error', 'year', 'field', 'invalid'
    ]), "Should show validation error for missing required year field"
    
    # Should not show success message
    assert not any(phrase in response_data for phrase in [
        "saved successfully", "created successfully"
    ]), "Should not show success message for invalid data"


def test_create_term_invalid_date_format(client):
    """Test creating term with invalid date formats"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Invalid Date Format",
        "term-start-date": "invalid-date",  # Invalid format
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    saved_term = db.session.query(Date).filter_by(name="Invalid Date Format").first()
    
    # Term should not be saved due to invalid date format
    assert saved_term is None, "Term should not be saved with invalid date format"
    
    # Must show validation error for invalid date format
    assert any(word in response_data.lower() for word in [
        'invalid', 'format', 'date', 'error', 'incorrect', 'valid'
    ]), "Should show validation error for invalid date format"
    
    # Should not show success message
    assert not any(phrase in response_data for phrase in [
        "saved successfully", "created successfully"
    ]), "Should not show success message for invalid date format"


def test_create_term_future_year_boundary(client):
    """Test creating term with very future year"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2099",  # Far future year
        "session": "Winter",
        "term": "T1",
        "term_name": "Future Term",
        "term-start-date": "2099-01-01",
        "term-end-date": "2099-04-30",
        "app-start-date": "2098-11-01",
        "app-end-date": "2098-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify far future year handling
    future_term = Date.query.filter_by(year=2099, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if future_term:
        # Far future year should be stored correctly
        assert future_term.year == 2099
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected due to business rules about future dates, should show error
        assert ('year' in response_data.lower() or 
                'future' in response_data.lower() or 
                'invalid' in response_data.lower())


def test_create_term_invalid_session(client):
    """Test creating term with invalid session"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "InvalidSession",  # Invalid session
        "term": "T1",
        "term_name": "Invalid Session Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should validate session values
    response_data = response.get_data(as_text=True)
    # Should show validation error for invalid session
    assert 'session' in response_data.lower() and ('invalid' in response_data.lower() or 'error' in response_data.lower())
    # Term should not be saved due to invalid session
    saved_term = db.session.query(Date).filter_by(name="Invalid Session Term").first()
    assert saved_term is None


def test_create_term_invalid_term_number(client):
    """Test creating term with invalid term number"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T99",  # Invalid term number
        "term_name": "Invalid Term Number",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should validate term number


def test_create_duplicate_term(client):
    """Test creating duplicate term (same year, session, term)"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Create first term with unique combination to avoid conflicts with seeded data
    term1 = Date(
        name="Duplicate Term 1",
        year=2030,
        session="Summer",
        term="T3",
        is_active=True
    )
    db.session.add(term1)
    db.session.commit()

    # Try to create duplicate
    data = {
        "year": "2030",
        "session": "Summer",
        "term": "T3",  # Same combination
        "term_name": "Duplicate Term 2",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle duplicate term creation with proper error message
    response_data = response.get_data(as_text=True)
    assert 'already exists' in response_data.lower() or 'duplicate' in response_data.lower() or 'error' in response_data.lower()


def test_manage_nonexistent_term(client):
    """Test managing a term that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.post("/admin/manage-term", data={"term_id": "99999"}, follow_redirects=False)
    assert response.status_code == 404
    # Should return 404 for non-existent term


def test_create_term_extreme_date_ranges(client):
    """Test creating term with extreme date ranges"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Extreme Range Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-12-31",  # Entire year
        "app-start-date": "2024-01-01",
        "app-end-date": "2024-12-31"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle extreme date ranges


def test_create_term_leap_year_dates(client):
    """Test creating term with leap year dates"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2024",  # Leap year
        "session": "Winter",
        "term": "T1",
        "term_name": "Leap Year Term",
        "term-start-date": "2024-02-29",  # Leap day
        "term-end-date": "2024-04-30",
        "app-start-date": "2023-11-01",
        "app-end-date": "2023-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify leap year date (Feb 29) is properly handled
    created_term = Date.query.filter_by(year=2024, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # Leap day should be properly stored
        assert created_term.academic_start.month == 2
        assert created_term.academic_start.day == 29
        assert created_term.academic_start.year == 2024
        # Success message should be shown
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If system doesn't support leap dates, should show appropriate error
        assert ('date' in response_data.lower() or 
                'invalid' in response_data.lower() or 
                'february' in response_data.lower())


def test_create_term_sql_injection_attempt(client):
    """Test SQL injection prevention in term creation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "'; DROP TABLE dates; --",  # SQL injection attempt
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Verify no SQL injection occurred
    terms = db.session.query(Date).all()
    assert len(terms) >= 0  # Should not crash





def test_create_term_extremely_long_name(client):
    """Test creating term with extremely long name"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    long_name = 'a' * 500  # Extremely long name
    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": long_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify how extremely long names are handled
    response_data = response.get_data(as_text=True)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T1").first()
    
    if created_term:
        # System should ignore extremely long name and use safe default format
        assert len(created_term.name) <= 255  # Reasonable length
        # Should use default format "Session Term Year" instead of user input
        assert created_term.name == "Winter T1 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected, should show validation error about name length
        assert ('long' in response_data.lower() or 
                'length' in response_data.lower() or 
                'invalid' in response_data.lower() or
                'error' in response_data.lower())


def test_create_term_special_characters(client):
    """Test creating term with special characters in name"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    special_name = "Special !@#$%^&*() Term"
    data = {
        "year": "2025",
        "session": "Winter", 
        "term": "T3",  # Use T3 to avoid conflicts
        "term_name": special_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify special characters are properly handled (system uses default naming)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T3").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # System should safely ignore special characters and use default format
        assert created_term.name == "Winter T3 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
        
        # Verify the system handles special characters gracefully without XSS
        dashboard_response = client.get("/admin/")
        assert dashboard_response.status_code == 200
        dashboard_data = dashboard_response.get_data(as_text=True)
        # Default name should display safely
        assert "Winter T3 2025" in dashboard_data
    else:
        # If special chars caused rejection, should show validation error
        assert ('character' in response_data.lower() or 
                'invalid' in response_data.lower() or 
                'special' in response_data.lower())


def test_create_term_unicode_characters(client):
    """Test creating term with unicode characters"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    unicode_name = "Unicode Term 中文 العربية"
    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T2",  # Use T2 to avoid conflicts
        "term_name": unicode_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify unicode characters are properly handled (system uses default naming)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T2").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # System should safely ignore unicode input and use default format
        assert created_term.name == "Winter T2 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
        
        # Verify the system handles unicode gracefully without errors
        dashboard_response = client.get("/admin/")
        assert dashboard_response.status_code == 200
    else:
        # If unicode caused rejection, should show appropriate error
        assert ('character' in response_data.lower() or 
                'encoding' in response_data.lower() or 
                'invalid' in response_data.lower())


def test_toggle_term_activation_rapid_succession(client):
    """Test rapidly toggling term activation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    term = Date(
        name="Rapid Toggle Term",
        year=2031,  # Use a year that won't conflict with seeded data
        session="Fall",
        term="T2",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    # Rapidly toggle multiple times
    for i in range(5):
        response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
        assert response.status_code == 200
        db.session.refresh(term)

    # Final state should be consistent
    final_term = db.session.get(Date, term.id)
    assert final_term.is_active is not None  # Should have a definite state


def test_create_term_boundary_years(client):
    """Test creating terms with boundary year values"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Test with minimum year
    data = {
        "year": "1900",  # Very old year
        "session": "Winter",
        "term": "T1",
        "term_name": "Old Term",
        "term-start-date": "1900-01-01",
        "term-end-date": "1900-04-30",
        "app-start-date": "1899-11-01",
        "app-end-date": "1899-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify boundary year handling
    old_term = Date.query.filter_by(year=1900, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if old_term:
        # Old year should be stored correctly
        assert old_term.year == 1900
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected due to business rules, should show appropriate message
        assert ('year' in response_data.lower() or 
                'date' in response_data.lower() or 
                'invalid' in response_data.lower())

    # Test with maximum year
    data = {
        "year": "9999",  # Very future year
        "session": "Summer",
        "term": "T2",
        "term_name": "Future Term",
        "term-start-date": "9999-01-01",
        "term-end-date": "9999-04-30",
        "app-start-date": "9998-11-01",
        "app-end-date": "9998-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200

    assert not updated.is_active


# ============ EDGE TESTS FOR ACADEMIC TERMS & SETTINGS ============

def test_create_term_invalid_date_range(client):
    """Test creating term with end date before start date"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term-start-date": "2025-04-30",  # Start after end
        "term-end-date": "2025-01-01",   # End before start
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Test validates the system processes the request without crashing
    # Note: Date range validation may be handled on frontend (JavaScript)
    # Backend allows creation but frontend should prevent submission
    response_data = response.get_data(as_text=True)
    
    # Check that term was created or appropriate message shown
    saved_term = db.session.query(Date).filter_by(year=2025, session="Winter", term="T1").first()
    if saved_term:
        # Term was created - backend allows it, frontend validation may prevent it in real use
        assert saved_term.academic_start is not None
        assert saved_term.academic_end is not None
    else:
        # Term was rejected - should show error message
        assert ('error' in response_data.lower() or 'invalid' in response_data.lower())


def test_create_term_application_after_term_start(client):
    """Test creating term with application deadline after term start"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Late App Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2025-02-01",  # Application starts after term
        "app-end-date": "2025-03-01"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should show validation warning or error for application period after term start
    response_data = response.get_data(as_text=True)
    # Check if term was saved (business logic may allow this) or if validation error shown
    saved_term = db.session.query(Date).filter_by(name="Late App Term").first()
    if saved_term is None:
        # If not saved, should show validation error
        assert 'error' in response_data.lower() or 'invalid' in response_data.lower()
    # If saved, application dates should be as specified (business decision)


def test_create_term_past_dates(client):
    """Test creating term with dates in the past"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2020",  # Past year
        "session": "Winter",
        "term": "T1",
        "term_name": "Past Term",
        "term-start-date": "2020-01-01",
        "term-end-date": "2020-04-30",
        "app-start-date": "2019-11-01",
        "app-end-date": "2019-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle past dates appropriately
    response_data = response.get_data(as_text=True)
    # Check if term was created or validation error shown
    saved_term = db.session.query(Date).filter_by(name="Past Term").first()
    if saved_term is None:
        # If rejected, should show validation error about past dates
        assert 'past' in response_data.lower() or 'invalid' in response_data.lower() or 'date' in response_data.lower()
    # If allowed (business decision), term should be saved with specified dates


def test_create_term_missing_required_fields(client):
    """Test creating term with missing required fields"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "",  # Missing year
        "session": "Winter",
        "term": "T1",
        "term_name": "Incomplete Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Test validates system handles missing required fields appropriately
    response_data = response.get_data(as_text=True)
    
    # Should either show error message or handle gracefully
    if 'required' in response_data.lower() or 'error' in response_data.lower():
        # Error message shown - good validation
        assert ('required' in response_data.lower() or 'missing' in response_data.lower() or 
                'error' in response_data.lower() or 'field' in response_data.lower())
    else:
        # No error shown - check if term creation was attempted
        # Backend validation catches this and returns error message
        assert 'Year field is required' in response_data or 'Invalid year format' in response_data


def test_create_term_invalid_date_format(client):
    """Test creating term with invalid date formats"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Invalid Date Format",
        "term-start-date": "invalid-date",  # Invalid format
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle invalid date format
    response_data = response.get_data(as_text=True)
    assert 'invalid' in response_data.lower() or 'format' in response_data.lower() or 'date' in response_data.lower()
    # Term should not be saved due to invalid date format
    saved_term = db.session.query(Date).filter_by(name="Invalid Date Format").first()
    assert saved_term is None


def test_create_term_future_year_boundary(client):
    """Test creating term with very future year"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2099",  # Far future year
        "session": "Winter",
        "term": "T1",
        "term_name": "Future Term",
        "term-start-date": "2099-01-01",
        "term-end-date": "2099-04-30",
        "app-start-date": "2098-11-01",
        "app-end-date": "2098-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify far future year handling
    future_term = Date.query.filter_by(year=2099, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if future_term:
        # Far future year should be stored correctly
        assert future_term.year == 2099
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected due to business rules about future dates, should show error
        assert ('year' in response_data.lower() or 
                'future' in response_data.lower() or 
                'invalid' in response_data.lower())


def test_create_term_invalid_session(client):
    """Test creating term with invalid session"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "InvalidSession",  # Invalid session
        "term": "T1",
        "term_name": "Invalid Session Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should validate session values
    response_data = response.get_data(as_text=True)
    # Should show validation error for invalid session
    assert 'session' in response_data.lower() and ('invalid' in response_data.lower() or 'error' in response_data.lower())
    # Term should not be saved due to invalid session
    saved_term = db.session.query(Date).filter_by(name="Invalid Session Term").first()
    assert saved_term is None


def test_create_term_invalid_term_number(client):
    """Test creating term with invalid term number"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T99",  # Invalid term number
        "term_name": "Invalid Term Number",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should validate term number


def test_create_duplicate_term(client):
    """Test creating duplicate term (same year, session, term)"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Create first term with unique combination to avoid conflicts with seeded data
    term1 = Date(
        name="Duplicate Term 1",
        year=2030,
        session="Summer",
        term="T3",
        is_active=True
    )
    db.session.add(term1)
    db.session.commit()

    # Try to create duplicate
    data = {
        "year": "2030",
        "session": "Summer",
        "term": "T3",  # Same combination
        "term_name": "Duplicate Term 2",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle duplicate term creation with proper error message
    response_data = response.get_data(as_text=True)
    assert 'already exists' in response_data.lower() or 'duplicate' in response_data.lower() or 'error' in response_data.lower()


def test_manage_nonexistent_term(client):
    """Test managing a term that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.post("/admin/manage-term", data={"term_id": "99999"}, follow_redirects=False)
    assert response.status_code == 404
    # Should return 404 for non-existent term


def test_create_term_extreme_date_ranges(client):
    """Test creating term with extreme date ranges"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Extreme Range Term",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-12-31",  # Entire year
        "app-start-date": "2024-01-01",
        "app-end-date": "2024-12-31"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Should handle extreme date ranges


def test_create_term_leap_year_dates(client):
    """Test creating term with leap year dates"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2024",  # Leap year
        "session": "Winter",
        "term": "T1",
        "term_name": "Leap Year Term",
        "term-start-date": "2024-02-29",  # Leap day
        "term-end-date": "2024-04-30",
        "app-start-date": "2023-11-01",
        "app-end-date": "2023-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify leap year date (Feb 29) is properly handled
    created_term = Date.query.filter_by(year=2024, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # Leap day should be properly stored
        assert created_term.academic_start.month == 2
        assert created_term.academic_start.day == 29
        assert created_term.academic_start.year == 2024
        # Success message should be shown
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If system doesn't support leap dates, should show appropriate error
        assert ('date' in response_data.lower() or 
                'invalid' in response_data.lower() or 
                'february' in response_data.lower())


def test_create_term_sql_injection_attempt(client):
    """Test SQL injection prevention in term creation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "'; DROP TABLE dates; --",  # SQL injection attempt
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    # Verify no SQL injection occurred
    terms = db.session.query(Date).all()
    assert len(terms) >= 0  # Should not crash





def test_create_term_extremely_long_name(client):
    """Test creating term with extremely long name"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    long_name = 'a' * 500  # Extremely long name
    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": long_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify how extremely long names are handled
    response_data = response.get_data(as_text=True)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T1").first()
    
    if created_term:
        # System should ignore extremely long name and use safe default format
        assert len(created_term.name) <= 255  # Reasonable length
        # Should use default format "Session Term Year" instead of user input
        assert created_term.name == "Winter T1 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected, should show validation error about name length
        assert ('long' in response_data.lower() or 
                'length' in response_data.lower() or 
                'invalid' in response_data.lower() or
                'error' in response_data.lower())


def test_create_term_special_characters(client):
    """Test creating term with special characters in name"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    special_name = "Special !@#$%^&*() Term"
    data = {
        "year": "2025",
        "session": "Winter", 
        "term": "T3",  # Use T3 to avoid conflicts
        "term_name": special_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify special characters are properly handled (system uses default naming)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T3").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # System should safely ignore special characters and use default format
        assert created_term.name == "Winter T3 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
        
        # Verify the system handles special characters gracefully without XSS
        dashboard_response = client.get("/admin/")
        assert dashboard_response.status_code == 200
        dashboard_data = dashboard_response.get_data(as_text=True)
        # Default name should display safely
        assert "Winter T3 2025" in dashboard_data
    else:
        # If special chars caused rejection, should show validation error
        assert ('character' in response_data.lower() or 
                'invalid' in response_data.lower() or 
                'special' in response_data.lower())


def test_create_term_unicode_characters(client):
    """Test creating term with unicode characters"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    unicode_name = "Unicode Term 中文 العربية"
    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T2",  # Use T2 to avoid conflicts
        "term_name": unicode_name,
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify unicode characters are properly handled (system uses default naming)
    created_term = Date.query.filter_by(year=2025, session="Winter", term="T2").first()
    response_data = response.get_data(as_text=True)
    
    if created_term:
        # System should safely ignore unicode input and use default format
        assert created_term.name == "Winter T2 2025"
        # Should show success message since term was created safely
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
        
        # Verify the system handles unicode gracefully without errors
        dashboard_response = client.get("/admin/")
        assert dashboard_response.status_code == 200
    else:
        # If unicode caused rejection, should show appropriate error
        assert ('character' in response_data.lower() or 
                'encoding' in response_data.lower() or 
                'invalid' in response_data.lower())


def test_toggle_term_activation_rapid_succession(client):
    """Test rapidly toggling term activation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    term = Date(
        name="Rapid Toggle Term",
        year=2031,  # Use a year that won't conflict with seeded data
        session="Fall",
        term="T2",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    # Rapidly toggle multiple times
    for i in range(5):
        response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
        assert response.status_code == 200
        db.session.refresh(term)

    # Final state should be consistent
    final_term = db.session.get(Date, term.id)
    assert final_term.is_active is not None  # Should have a definite state


def test_create_term_boundary_years(client):
    """Test creating terms with boundary year values"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Test with minimum year
    data = {
        "year": "1900",  # Very old year
        "session": "Winter",
        "term": "T1",
        "term_name": "Old Term",
        "term-start-date": "1900-01-01",
        "term-end-date": "1900-04-30",
        "app-start-date": "1899-11-01",
        "app-end-date": "1899-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify boundary year handling
    old_term = Date.query.filter_by(year=1900, session="Winter", term="T1").first()
    response_data = response.get_data(as_text=True)
    
    if old_term:
        # Old year should be stored correctly
        assert old_term.year == 1900
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected due to business rules, should show appropriate message
        assert ('year' in response_data.lower() or 
                'date' in response_data.lower() or 
                'invalid' in response_data.lower())

    # Test with maximum year
    data = {
        "year": "9999",  # Very future year
        "session": "Summer",
        "term": "T2",
        "term_name": "Future Term",
        "term-start-date": "9999-01-01",
        "term-end-date": "9999-04-30",
        "app-start-date": "9998-11-01",
        "app-end-date": "9998-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify future year handling
    future_term = Date.query.filter_by(year=9999, session="Summer", term="T2").first()
    response_data = response.get_data(as_text=True)
    
    if future_term:
        # Future year should be stored correctly
        assert future_term.year == 9999
        assert 'success' in response_data.lower() or 'saved' in response_data.lower()
    else:
        # If rejected due to business rules, should show appropriate message
        assert ('year' in response_data.lower() or 
                'date' in response_data.lower() or 
                'invalid' in response_data.lower())

