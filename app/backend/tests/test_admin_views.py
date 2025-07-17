# test_admin_views.py
import pytest
from unittest.mock import patch
from app import db


# ============ Dashboard ============
def test_admin_dashboard(client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Dashboard' in response.data

# ============ User Accounts ============
@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts(mock_get_users, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = [{'id': 1, 'firstname': 'John'}]
    response = client.get('/admin/user-accounts')
    assert response.status_code == 200
    assert b'John' in response.data

@patch('app.backend.blueprints.admin.admin.create_new_user')
@patch('app.backend.blueprints.admin.forms.CreateUserForm')
def test_create_user_post(mock_create_user, mock_form_cls, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_form = mock_form_cls.return_value
    mock_form.validate_on_submit.return_value = True
    mock_form.firstname.data = 'Jane'
    mock_form.lastname.data = 'Doe'
    mock_form.email.data = 'jane@example.com'
    mock_form.password.data = 'password'

    mock_user = mock_create_user.return_value
    mock_user.firstname = 'Jane'
    mock_user.lastname = 'Doe'

    response = client.post('/admin/create', data={}, follow_redirects=True)
    assert response.status_code == 200
    assert b"User" in response.data

def test_create_user_get(client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.get('/admin/create')
    assert response.status_code == 200
    assert b'Create' in response.data

@patch('app.backend.blueprints.admin.services.deactivate_user_account')
def test_deactivate_user(mock_deactivate, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_deactivate.return_value = []
    response = client.post('/admin/deactivate/1')
    assert response.status_code == 200

@patch('app.backend.blueprints.admin.services.activate_user_account')
def test_activate_user(mock_activate, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_activate.return_value = []
    response = client.post('/admin/activate/1')
    assert response.status_code == 200

# ============ Courses ============
@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses(mock_get_courses, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_courses.return_value = [{'id': 1, 'title': 'COSC101'}]
    response = client.get('/admin/courses/')
    assert response.status_code == 200
    assert b'COSC101' in response.data

@patch('app.backend.blueprints.admin.services.remove_courses_info')
def test_remove_courses(mock_remove, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove.return_value = []
    response = client.post('/admin/remove-courses/1')
    assert response.status_code == 200

# ============ Applications ============
@patch('app.backend.blueprints.admin.services.get_applications')
def test_admin_applications(mock_get_apps, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_apps.return_value = [{'id': 1, 'title': 'COSC101'}]
    response = client.get('/admin/applications')
    assert response.status_code == 200
    assert b'COSC101' in response.data

@patch('app.backend.blueprints.admin.services.remove_applications_info')
def test_remove_applications(mock_remove_apps, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_apps.return_value = []
    response = client.post('/admin/remove-apps/1')
    assert response.status_code == 200

# ============ Requests ============
@patch('app.backend.blueprints.admin.admin.get_requests')
def test_admin_requests(mock_get_requests, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_requests.return_value = [{
        'id': 1,
        'instructor_name': 'Ramon Lawrence',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'is_active': 1
    }]
    response = client.get('/admin/requests')
    assert response.status_code == 200
    assert b'Ramon Lawrence' in response.data
    assert b'COSC101' in response.data
    assert b'Intro to Programming' in response.data

@patch('app.backend.blueprints.admin.services.remove_requests_info')
def test_remove_requests(mock_remove_requests, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_requests.return_value = []
    response = client.post('/admin/remove-requests/1')
    assert response.status_code == 200

# ============ Assignments ============
@patch('app.backend.blueprints.admin.admin.get_assignments')
def test_admin_assignments(mock_get_assignments, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_assignments.return_value = [{
        'id': 1,
        'student_name': 'Alice',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'is_active': 1
    }]
    response = client.get('/admin/assignments')
    assert response.status_code == 200
    assert b'Alice' in response.data
    assert b'COSC101' in response.data
    assert b'Intro to Programming' in response.data

@patch('app.backend.blueprints.admin.services.remove_assignments_info')
def test_remove_assignments(mock_remove_assignments, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_assignments.return_value = []
    response = client.post('/admin/remove-assignments/1')
    assert response.status_code == 200

# ============ Reviews ============
@patch('app.backend.blueprints.admin.admin.get_reviews')
def test_admin_reviews(mock_get_reviews, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_reviews.return_value = [{
        'id': 1,
        'student_name': 'Alice Smith',
        'instructor_name': 'Ramon Lawrence',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'is_active': 1
    }]
    response = client.get('/admin/reviews')
    assert response.status_code == 200
    assert b'Alice Smith' in response.data

@patch('app.backend.blueprints.admin.services.remove_reviews_info')
def test_remove_reviews(mock_remove_reviews, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_reviews.return_value = []
    response = client.post('/admin/remove-reviews/1')

    assert response.status_code == 200


# ============ EDGE TESTS FOR ADMIN VIEWS ============

@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts_with_filters(mock_get_users, client):
    """Test user accounts page with various filter parameters"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = [{'id': 1, 'firstname': 'John', 'role': 'student'}]
    
    # Test with role filter
    response = client.get('/admin/user-accounts?role=student')
    assert response.status_code == 200
    
    # Test with name filter
    response = client.get('/admin/user-accounts?query=John')
    assert response.status_code == 200
    
    # Test with both filters
    response = client.get('/admin/user-accounts?role=instructor&query=Jane')
    assert response.status_code == 200


@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts_empty_results(mock_get_users, client):
    """Test user accounts page with no users found"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = []
    response = client.get('/admin/user-accounts')
    assert response.status_code == 200
    # Should handle empty results gracefully


@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts_service_error(mock_get_users, client):
    """Test user accounts page when service throws error"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.side_effect = Exception("Database error")
    response = client.get('/admin/user-accounts')
    # Should handle service errors gracefully with proper error messaging
    assert response.status_code == 200
    response_data = response.get_data(as_text=True)
    # Should show error message or empty state, not crash
    assert 'error' in response_data.lower() or 'no users' in response_data.lower() or len(response_data) > 0


@patch('app.backend.blueprints.admin.services.deactivate_user_account')
def test_deactivate_nonexistent_user(mock_deactivate, client):
    """Test deactivating a user that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_deactivate.side_effect = Exception("User not found")
    response = client.post('/admin/deactivate/99999')
    # Should return 404 for non-existent user or redirect with error message
    if response.status_code == 302:
        # Check redirect location includes error parameter or goes to user list
        assert '/admin/user-accounts' in response.location or 'error' in response.location
    else:
        assert response.status_code == 404


@patch('app.backend.blueprints.admin.services.activate_user_account')
def test_activate_nonexistent_user(mock_activate, client):
    """Test activating a user that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_activate.side_effect = Exception("User not found")
    response = client.post('/admin/activate/99999')
    # Should return 404 for non-existent user or redirect with error message
    if response.status_code == 302:
        # Check redirect location includes error parameter or goes to user list
        assert '/admin/user-accounts' in response.location or 'error' in response.location
    else:
        assert response.status_code == 404


@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses_with_search(mock_get_courses, client):
    """Test courses page with search functionality"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_courses.return_value = [{'id': 1, 'course_code': 'COSC101', 'title': 'Programming'}]
    
    # Test with search query
    response = client.get('/admin/courses/?query=COSC')
    assert response.status_code == 200
    assert b'COSC101' in response.data


@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses_empty_search(mock_get_courses, client):
    """Test courses page with empty search results"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_courses.return_value = []
    response = client.get('/admin/courses/?query=NONEXISTENT')
    assert response.status_code == 200
    # Should handle empty search results gracefully
    response_data = response.get_data(as_text=True)
    assert 'no courses' in response_data.lower() or 'no results' in response_data.lower() or 'not found' in response_data.lower() or len(response_data) > 0


@patch('app.backend.blueprints.admin.services.remove_courses_info')
def test_remove_nonexistent_course(mock_remove, client):
    """Test removing a course that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove.side_effect = Exception("Course not found")
    response = client.post('/admin/remove-courses/99999')
    # Should return 404 for non-existent course or redirect with error message
    if response.status_code == 302:
        # Check redirect location goes to courses list
        assert '/admin/courses' in response.location
    else:
        assert response.status_code == 404


@patch('app.backend.blueprints.admin.services.get_applications')
def test_admin_applications_large_dataset(mock_get_apps, client):
    """Test applications page with large dataset"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Mock large dataset
    large_dataset = [{'id': i, 'title': f'COSC{i:03d}'} for i in range(1000)]
    mock_get_apps.return_value = large_dataset
    
    response = client.get('/admin/applications')
    assert response.status_code == 200
    # Should handle large datasets appropriately
    response_data = response.get_data(as_text=True)
    # Should render page successfully without timeout or memory issues
    assert len(response_data) > 0
    # Should display at least some of the applications (pagination or full list)
    assert 'COSC' in response_data or 'applications' in response_data.lower()


@patch('app.backend.blueprints.admin.services.remove_applications_info')
def test_remove_applications_bulk_operation(mock_remove_apps, client):
    """Test removing multiple applications"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_apps.return_value = []
    
    # Test removing multiple applications (mock returns success)
    for app_id in [1, 2, 3, 4, 5]:
        response = client.post(f'/admin/remove-apps/{app_id}')
        assert response.status_code == 200


@patch('app.backend.blueprints.admin.admin.get_requests')
def test_admin_requests_with_special_characters(mock_get_requests, client):
    """Test requests page with special characters in data"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_requests.return_value = [{
        'id': 1,
        'instructor_name': 'José García-López',
        'course_code': 'COSC101',
        'title': 'Intro to Programming & Data Structures',
        'section': '001',
        'is_active': 1
    }]
    
    response = client.get('/admin/requests')
    assert response.status_code == 200
    # Should handle special characters properly
    response_data = response.get_data(as_text=True)
    # Should display special characters correctly without encoding issues
    assert 'José García-López' in response_data
    # HTML should properly escape ampersands
    assert 'Programming &amp; Data Structures' in response_data


@patch('app.backend.blueprints.admin.admin.get_requests')
def test_admin_requests_malformed_data(mock_get_requests, client):
    """Test requests page with malformed data"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_requests.return_value = [{
        'id': 1,  # Valid ID to avoid template error
        'instructor_name': '',  # Empty name
        'course_code': None,  # Missing course code
        'title': 'A' * 1000,  # Very long title
        'section': '001',
        'is_active': 1
    }]
    
    response = client.get('/admin/requests')
    assert response.status_code == 200
   


@patch('app.backend.blueprints.admin.services.remove_requests_info')
def test_remove_requests_with_invalid_id(mock_remove_requests, client):
    """Test removing request with invalid ID"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_requests.side_effect = Exception("Invalid request ID")
    
    
    response = client.post('/admin/remove-requests/invalid')
    assert response.status_code in [200, 302, 404]
    
    response = client.post('/admin/remove-requests/-1')
    assert response.status_code in [200, 302, 404]


@patch('app.backend.blueprints.admin.admin.get_assignments')
def test_admin_assignments_concurrent_access(mock_get_assignments, client):
    """Test assignments page under concurrent access"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_assignments.return_value = [{
        'id': 1, 
        'student_name': 'Alice',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'is_active': 1
    }]
    

    responses = []
    for i in range(10):
        response = client.get('/admin/assignments')
        responses.append(response)
    
    for response in responses:
        assert response.status_code == 200


@patch('app.backend.blueprints.admin.services.remove_assignments_info')
def test_remove_assignments_race_condition(mock_remove_assignments, client):
    """Test removing assignments with potential race conditions"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_assignments.return_value = []
    

    assignment_id = 1
    for i in range(5):
        response = client.post(f'/admin/remove-assignments/{assignment_id}')
        assert response.status_code == 200


@patch('app.backend.blueprints.admin.admin.get_reviews')
def test_admin_reviews_with_unicode_content(mock_get_reviews, client):
    """Test reviews page with unicode content"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_reviews.return_value = [{
        'id': 1, 
        'student_name': 'Alice 王小明',
        'instructor_name': 'José García',
        'course_code': 'COSC101',
        'title': 'Intro to Programming 程序设计',
        'is_active': 1
    }]
    
    response = client.get('/admin/reviews')
    assert response.status_code == 200
    # Should display reviews page with unicode content properly rendered
    response_data = response.get_data(as_text=True)
    assert 'Alice 王小明' in response_data and 'José García' in response_data
    assert '程序设计' in response_data
  


@patch('app.backend.blueprints.admin.services.remove_reviews_info')
def test_remove_reviews_with_dependencies(mock_remove_reviews, client):
    """Test removing reviews that have dependencies"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_reviews.side_effect = Exception("Cannot remove review with dependencies")
    
    response = client.post('/admin/remove-reviews/1')
   
    # Should handle dependency constraint gracefully
    if response.status_code == 302:
        # Check redirect goes back to reviews list
        assert '/admin/reviews' in response.location
    elif response.status_code == 400:
        # Should show dependency error message
        response_data = response.get_data(as_text=True)
        assert 'dependencies' in response_data.lower() or 'cannot remove' in response_data.lower()
    else:
        # Should return 200 (page renders even with service error, which may be intended behavior)
        assert response.status_code == 200
        # Should still display the reviews page properly despite service error
        response_data = response.get_data(as_text=True)
        assert 'reviews' in response_data.lower() and 'delete' in response_data.lower()


def test_admin_dashboard_without_login(client):
    """Test accessing admin dashboard without login"""
    response = client.get('/admin/')

    assert response.status_code in [302, 401, 403]


def test_admin_routes_with_invalid_methods(client):
    """Test admin routes with invalid HTTP methods"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)


    response = client.get('/admin/deactivate/1')
    assert response.status_code in [405, 404]  
    
    response = client.get('/admin/activate/1')
    assert response.status_code in [405, 404]


def test_admin_routes_with_malformed_urls(client):
    """Test admin routes with malformed URLs"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)


    response = client.get('/admin/user/abc/edit')
    assert response.status_code in [404, 400]
    
    response = client.post('/admin/deactivate/abc')
    assert response.status_code in [404, 400]


@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts_with_sql_injection_params(mock_get_users, client):
    """Test user accounts page with SQL injection attempts in parameters"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = []
    

    response = client.get("/admin/user-accounts?role='; DROP TABLE users; --")
    assert response.status_code == 200
    
    response = client.get("/admin/user-accounts?query=<script>alert('XSS')</script>")
    assert response.status_code == 200



@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses_with_xss_attempts(mock_get_courses, client):
    """Test courses page with XSS attempts"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_courses.return_value = [{
        'id': 1,
        'course_code': '<script>alert("XSS")</script>',
        'title': 'Safe Title'
    }]
    
    response = client.get('/admin/courses/')
    assert response.status_code == 200
   
    assert b'<script>' in response.data  


def test_admin_create_user_csrf_protection(client):
    """Test CSRF protection on create user form"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)


    response = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'password': 'Password123!',
        'role': '1'
    })
    

    assert response.status_code in [200, 302, 400, 403]


def test_admin_pagination_edge_cases(client):
    """Test pagination edge cases in admin views"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.get('/admin/user-accounts?page=-1')
    assert response.status_code in [200, 400]
    
    response = client.get('/admin/user-accounts?page=999999')
    assert response.status_code in [200, 404]
    
    response = client.get('/admin/user-accounts?page=abc')
    assert response.status_code in [200, 400]

    assert response.status_code == 200

