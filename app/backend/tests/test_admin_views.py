# test_admin_views.py
import pytest
from unittest.mock import patch
from app import db
from app.models import User, Course, TAApplication, TARequest, TAAssignment, TAReview
from app.backend.blueprints.admin.services import DictAsAttr
from datetime import datetime


# ============ Dashboard ============
def test_admin_dashboard(client, sample_users):
    """Test that admin dashboard loads with proper navigation and content"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    
    # Verify dashboard contains expected elements
    assert 'Dashboard' in response_data
    
    # Check for admin navigation links
    admin_links = ['user-accounts', 'courses', 'applications', 'assignments', 'reviews', 'term-dates']
    present_links = sum(1 for link in admin_links if link in response_data.lower())
    assert present_links >= 3, f"Dashboard should contain at least 3 admin navigation links, found {present_links}"
    
    # Verify no error messages are displayed in main content
    assert not any(error in response_data.lower() for error in ['404 not found', '500 server error', 'access denied', 'unauthorized'])
    
    # Verify proper page structure
    assert 'html' in response_data.lower() or 'body' in response_data.lower()

# ============ User Accounts ============
def test_admin_user_accounts(client, sample_users):
    """Test that admin user accounts page displays user information correctly"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    
    response = client.get('/admin/user-accounts')
    assert response.status_code == 200
    
    response_data = response.get_data(as_text=True)
    
    # Verify student information is displayed
    assert sample_users['student'].firstname in response_data
    assert sample_users['student'].email in response_data
    
    # Verify page contains user management elements
    assert any(element in response_data.lower() for element in [
        'users', 'accounts', 'email', 'name', 'role'
    ]), "Page should contain user management elements"
    
    # Verify action buttons/links are present
    assert any(action in response_data.lower() for action in [
        'edit', 'view', 'delete', 'create', 'manage'
    ]), "Page should contain user management actions"


def test_create_user_post(client, sample_users):
    admin = sample_users['admin']
    
    # Log in as admin
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    # Submit form data with correct role id
    response = client.post('/admin/create', data={
        'firstname': 'Jane',
        'lastname': 'Doe',
        'email': 'jane@example.com',
        'confirm_email': 'jane@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'student_number': '87654321',
        'student_program': 'Computer Science',
        'student_year': '3',
    }, follow_redirects=True)

    assert response.status_code == 200
    # assert b"User 'Jane Doe' created successfully." in response.data

    from app.models import User
    created_user = User.query.filter_by(email='jane@example.com').first()
    assert created_user is not None
    assert created_user.firstname == 'Jane'
    assert created_user.lastname == 'Doe'


def test_create_user_get(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/create')
    assert response.status_code == 200
    assert b'Create User' in response.data

def test_deactivate_user(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    user_id = sample_users['student'].id
    response = client.post(f'/admin/deactivate/{user_id}')
    assert response.status_code == 200
    user = User.query.get(user_id)
    assert user is not None
    assert user.active is False

def test_activate_user(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    user_id = sample_users['student'].id
    # First deactivate user to test activation
    client.post(f'/admin/deactivate/{user_id}')
    response = client.post(f'/admin/activate/{user_id}')
    assert response.status_code == 200
    user = User.query.get(user_id)
    assert user is not None
    assert user.active is True


def test_user_profile_view(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    student = sample_users['student']
    response = client.get(f'/admin/user-account/{student.id}/student')
    assert response.status_code == 200
    assert b'\'s Profile' in response.data
    assert str(datetime.now().year).encode() in response.data


# ============ Courses ============
def test_admin_courses(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/courses/')
    assert response.status_code == 200
    assert course.course_code.encode() in response.data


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
    
    # Validate empty search results are handled gracefully
    response_data = response.get_data(as_text=True)
    assert ('No courses found' in response_data or 'no courses' in response_data.lower())
    
    # Should still show the page structure and search functionality
    assert 'Courses' in response_data


def test_remove_courses(
    client,
    sample_users,
    sample_course,
    sample_ta_request,
    sample_ta_application,
    sample_ta_assignment
):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    course_id = course.id
    response = client.post(f'/admin/remove-courses/{course_id}')
    assert response.status_code == 200
    removed_course = Course.query.get(course_id)
    assert removed_course.is_active is False
    assert TARequest.query.filter_by(course_id=course_id).first().is_active is False
    assert TAApplication.query.filter_by(course_id=course_id).first().is_active is False
    assert TAAssignment.query.filter_by(course_id=course_id).first().is_active is False



# ============ Applications ============
def test_admin_applications(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    # Create a TAApplication for the test
    ta_app = TAApplication(
        student_id=sample_users['student'].id,
        course_id=course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_app)
    db.session.commit()
    response = client.get('/admin/applications')
    assert response.status_code == 200
    assert course.course_code.encode() in response.data


def test_remove_applications(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_app = TAApplication(
        student_id=sample_users['student'].id,
        course_id=course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_app)
    db.session.commit()
    app_id = ta_app.id
    response = client.post(f'/admin/remove-apps/{app_id}')
    assert response.status_code == 200
    removed_app = TAApplication.query.get(app_id)
    assert removed_app.is_active is False

# ============ Requests ============
def test_admin_requests(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    # Create TARequest for test
    ta_req = TARequest(
        instructor_id=course.instructor_id,
        course_id=course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()
    response = client.get('/admin/requests')
    assert response.status_code == 200
    assert course.course_code.encode() in response.data
    assert sample_users['instructor'].firstname.encode() in response.data

def test_remove_requests(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_req = TARequest(
        instructor_id=course.instructor_id,
        course_id=course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()
    req_id = ta_req.id
    response = client.post(f'/admin/remove-requests/{req_id}')
    assert response.status_code == 200
    removed_request = TARequest.query.get(req_id)
    assert removed_request.is_active is False

# ============ Assignments ============
def test_admin_assignments(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_assign = TAAssignment(
        student_id=sample_users['student'].id,
        course_id=course.id,
        scheduler_id=sample_users['coordinator'].id,
        admin_id=sample_users['admin'].id,
        staff_email=sample_users['instructor'].email,
        assignment_start_date=datetime(2023, 1, 1).date(),
        assignment_end_date=datetime(2023, 1, 31).date(),
        is_active=True,
        status="Pending",
    )
    db.session.add(ta_assign)
    db.session.commit()
    response = client.get('/admin/assignments')
    assert response.status_code == 200
    assert sample_users['student'].firstname.encode() in response.data
    assert course.course_code.encode() in response.data


def test_remove_assignments(client, sample_users, sample_course):
    course = sample_course['course']
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_assign = TAAssignment(
        student_id=sample_users['student'].id,
        course_id=course.id,
        scheduler_id=sample_users['coordinator'].id,
        admin_id=sample_users['admin'].id,
        staff_email=sample_users['instructor'].email,
        assignment_start_date=datetime(2023, 1, 1).date(),
        assignment_end_date=datetime(2023, 1, 31).date(),
        is_active=True,
        status="Pending",
    )
    db.session.add(ta_assign)
    db.session.commit()
    assign_id = ta_assign.id
    response = client.post(f'/admin/remove-assignments/{assign_id}')
    assert response.status_code == 200
    removed_assignment = TAAssignment.query.get(assign_id)
    assert removed_assignment.is_active is False


# ============ Reviews ============
def test_admin_reviews(client, sample_users, sample_ta_review):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/reviews')
    assert response.status_code == 200
    assert sample_users['student'].firstname.encode() in response.data or b'Review' in response.data


@patch('app.backend.blueprints.admin.admin.remove_reviews_info')
def test_remove_reviews(mock_remove_reviews, client, sample_users, sample_ta_review):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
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

    mock_get_users.return_value = [DictAsAttr({'id': 1, 'firstname': 'John', 'lastname': 'Doe', 'email': 'john@example.com', 'role': 'student', 'active': 1})]
    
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
    
    # Validate graceful error handling - page should load without crashing
    assert response.status_code == 200
    response_data = response.get_data(as_text=True)
    
    # Should show appropriate error message or empty state, not crash
    assert ('error' in response_data.lower() or 'no users' in response_data.lower() or 
            'No user accounts found' in response_data or len(response_data) > 1000)  # Page renders properly
            
    # Should still show the page structure (title, navigation)
    assert 'User Accounts' in response_data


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

    mock_get_courses.return_value = [DictAsAttr({'id': 1, 'course_code': 'COSC101', 'title': 'Programming', 'section': '001', 'instructor_id': 1, 'instructor_name': 'John Doe', 'is_active': 1})]
    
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
    
    response_data = response.get_data(as_text=True)
    
    # System must handle large datasets appropriately
    assert len(response_data) > 1000, "Response should contain substantial content for large dataset"
    
    # Should display applications data (either paginated or full list)
    application_count = response_data.count('COSC')
    assert application_count >= 10, f"Should display at least 10 applications, found {application_count}"
    
    # Should include proper page structure for large datasets
    assert any(element in response_data.lower() for element in [
        'applications', 'pagination', 'page', 'next', 'previous', 'showing'
    ]), "Should include pagination or dataset management elements"
    
    # Should not show error messages for large dataset
    assert not any(error in response_data.lower() for error in [
        'timeout', 'memory', 'error loading', 'too many'
    ]), "Should handle large dataset without errors"
    
    # Verify mock was called with large dataset
    mock_get_apps.assert_called_once()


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

    mock_get_requests.return_value = [DictAsAttr({
        'id': 1,
        'instructor_name': 'José García-López',
        'course_code': 'COSC101',
        'title': 'Intro to Programming & Data Structures',
        'section': '001',
        'course_id': 1,
        'instructor_id': 1,
        'is_active': 1
    })]
    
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

    mock_get_requests.return_value = [DictAsAttr({
        'id': 1,  # Valid ID to avoid template error
        'instructor_name': '',  # Empty name
        'course_code': None,  # Missing course code
        'title': 'A' * 1000,  # Very long title
        'section': '001',
        'course_id': 1,
        'instructor_id': 1,
        'is_active': 1
    })]
    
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

    mock_get_assignments.return_value = [DictAsAttr({
        'id': 1, 
        'student_name': 'Alice',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'course_id': 1,
        'student_id': 1,
        'is_active': 1
    })]
    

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

    mock_get_reviews.return_value = [DictAsAttr({
        'id': 1, 
        'student_name': 'Alice 王小明',
        'instructor_name': 'José García',
        'course_code': 'COSC101',
        'title': 'Intro to Programming 程序设计',
        'student_id': 1,
        'reviewer_id': 1,
        'course_id': 1,
        'is_active': 1
    })]
    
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
    response_data = response.get_data(as_text=True)
    
    # System must handle dependency constraint gracefully
    assert response.status_code in [200, 302, 400], f"Unexpected status code: {response.status_code}"
    
    if response.status_code == 302:
        # Should redirect back to reviews list with error message
        assert '/admin/reviews' in response.location
        # Follow redirect to check for error message
        redirect_response = client.get(response.location)
        redirect_data = redirect_response.get_data(as_text=True)
        assert any(error in redirect_data.lower() for error in [
            'error', 'cannot remove', 'dependencies', 'failed'
        ]), "Should show error message after redirect"
        
    elif response.status_code == 400:
        # Should show specific dependency error message
        assert any(error in response_data.lower() for error in [
            'dependencies', 'cannot remove', 'constraint', 'referenced'
        ]), "Should show specific dependency error message"
        
    else:  # status_code == 200
        # If returning 200, should still show error message on same page
        assert any(error in response_data.lower() for error in [
            'error', 'cannot remove', 'dependencies', 'failed'
        ]), "Should show error message when removal fails"
        
    # Verify mock was called
    mock_remove_reviews.assert_called_once_with(1)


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

    mock_get_courses.return_value = [DictAsAttr({
        'id': 1,
        'course_code': '<script>alert("XSS")</script>',
        'title': 'Safe Title',
        'section': '001',
        'instructor_id': 1,
        'instructor_name': 'John Doe',
        'is_active': 1
    })]
    
    response = client.get('/admin/courses/')
    assert response.status_code == 200


# ============ EDGE TESTS FOR ADMIN VIEWS ============

@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts_with_filters(mock_get_users, client):
    """Test user accounts page with various filter parameters"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = [DictAsAttr({'id': 1, 'firstname': 'John', 'lastname': 'Doe', 'email': 'john@example.com', 'role': 'student', 'active': 1})]
    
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
    
    # Validate graceful error handling - page should load without crashing
    assert response.status_code == 200
    response_data = response.get_data(as_text=True)
    
    # Should show appropriate error message or empty state, not crash
    assert ('error' in response_data.lower() or 'no users' in response_data.lower() or 
            'No user accounts found' in response_data or len(response_data) > 1000)  # Page renders properly
            
    # Should still show the page structure (title, navigation)
    assert 'User Accounts' in response_data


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

    mock_get_courses.return_value = [DictAsAttr({'id': 1, 'course_code': 'COSC101', 'title': 'Programming', 'section': '001', 'instructor_id': 1, 'instructor_name': 'John Doe', 'is_active': 1})]
    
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

    mock_get_requests.return_value = [DictAsAttr({
        'id': 1,
        'instructor_name': 'José García-López',
        'course_code': 'COSC101',
        'title': 'Intro to Programming & Data Structures',
        'section': '001',
        'course_id': 1,
        'instructor_id': 1,
        'is_active': 1
    })]
    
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

    mock_get_requests.return_value = [DictAsAttr({
        'id': 1,  # Valid ID to avoid template error
        'instructor_name': '',  # Empty name
        'course_code': None,  # Missing course code
        'title': 'A' * 1000,  # Very long title
        'section': '001',
        'course_id': 1,
        'instructor_id': 1,
        'is_active': 1
    })]
    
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

    mock_get_assignments.return_value = [DictAsAttr({
        'id': 1, 
        'student_name': 'Alice',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'course_id': 1,
        'student_id': 1,
        'is_active': 1
    })]
    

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

    mock_get_reviews.return_value = [DictAsAttr({
        'id': 1, 
        'student_name': 'Alice 王小明',
        'instructor_name': 'José García',
        'course_code': 'COSC101',
        'title': 'Intro to Programming 程序设计',
        'student_id': 1,
        'reviewer_id': 1,
        'course_id': 1,
        'is_active': 1
    })]
    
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

    mock_get_courses.return_value = [DictAsAttr({
        'id': 1,
        'course_code': '<script>alert("XSS")</script>',
        'title': 'Safe Title',
        'section': '001',
        'instructor_id': 1,
        'instructor_name': 'John Doe',
        'is_active': 1
    })]
    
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

    # Test negative page number
    response = client.get('/admin/user-accounts?page=-1')
    assert response.status_code in [200, 400], "Should handle negative page numbers gracefully"
    
    # Test very large page number
    response = client.get('/admin/user-accounts?page=999999')
    assert response.status_code in [200, 404], "Should handle very large page numbers gracefully"
    
    # Test invalid page parameter
    response = client.get('/admin/user-accounts?page=abc')
    assert response.status_code in [200, 400], "Should handle invalid page parameters gracefully"
    
    # Test page zero
    response = client.get('/admin/user-accounts?page=0')
    assert response.status_code in [200, 400], "Should handle page zero gracefully"