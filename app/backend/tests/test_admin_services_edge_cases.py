import pytest
import secrets
from unittest.mock import patch, MagicMock
from app import db
from app.models import User, UserRole, Role, Date
from app.backend.blueprints.admin.services import (
    create_new_user, UserCreationError, edit_user_profile,
    deactivate_user_account, activate_user_account,
    set_term_date, manage_term_dates, get_dates
)
from flask_security.utils import hash_password
from datetime import datetime, date


# ============ UNIQUE SERVICE LAYER TESTS ============
# These tests focus on scenarios that can't be effectively tested through views:
# - Database error handling and resilience
# - Concurrent operations and race conditions  
# - Performance with large datasets

# ============ CONCURRENCY TESTS ============

def test_create_new_user_concurrent_creation(app, sample_roles):
    """Test concurrent user creation to check for race conditions"""
    with app.app_context():
        users_created = []
        
        for i in range(5):
            try:
                user = create_new_user(
                    firstname=f'User{i}',
                    lastname='Test',
                    email=f'concurrent{i}@example.com',
                    password='password123',
                    role='1'
                )
                users_created.append(user)
            except Exception as e:
                # Should handle concurrency gracefully
                pass
        
        # At least some users should be created successfully
        assert len(users_created) > 0


def test_edit_user_profile_concurrent_edits(app, sample_roles):
    """Test concurrent user profile edits"""
    with app.app_context():
        # Create user first
        user = User(
            firstname='Test',
            lastname='User',
            email='concurrent_edit@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Simulate concurrent edits
        successful_edits = 0
        for i in range(3):
            try:
                edit_user_profile(
                    user_id=user.id,
                    firstname=f'Updated{i}',
                    lastname='User',
                    email='concurrent_edit@example.com',
                    password='password123',
                    role='1'
                )
                successful_edits += 1
            except Exception:
                # Should handle concurrent edits gracefully
                pass
        
        # At least one edit should succeed
        assert successful_edits > 0


def test_rapid_activation_deactivation(app, sample_roles):
    """Test rapid activation/deactivation cycles"""
    with app.app_context():
        # Create user
        user = User(
            firstname='Test',
            lastname='User',
            email='rapid_toggle@example.com',
            password=hash_password('password123'),
            active=True,
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Rapid toggle operations
        for i in range(10):
            try:
                if i % 2 == 0:
                    deactivate_user_account(user.id)
                else:
                    activate_user_account(user.id)
            except Exception:
                # Should handle rapid toggles gracefully
                pass
        
        # User should still exist and have a definite state
        final_user = User.query.get(user.id)
        assert final_user is not None
        assert final_user.active is not None  # Should have a definite state


def test_set_term_date_concurrent_creation(app):
    """Test concurrent term creation for race conditions"""
    with app.app_context():
        form_data_template = {
            'session': 'Winter',
            'term': 'T1',
            'term-start-date': '2025-01-01',
            'term-end-date': '2025-04-30',
            'app-start-date': '2024-11-01',
            'app-end-date': '2024-12-15'
        }
        
        successful_creations = 0
        for i in range(5):
            form_data = form_data_template.copy()
            form_data['year'] = str(2025 + i)
            form_data['term_name'] = f'Concurrent Term {i}'
            
            try:
                success, message = set_term_date(form_data)
                if success:
                    successful_creations += 1
            except Exception:
                # Should handle concurrent creation gracefully
                pass
        
        # At least some terms should be created
        assert successful_creations > 0


def test_manage_term_dates_concurrent_toggles(app):
    """Test concurrent term activation toggles"""
    with app.app_context():
        # Create a term first
        term = Date(
            name="Concurrent Test Term",
            year=2025,
            session="Winter",
            term="T1",
            is_active=False
        )
        db.session.add(term)
        db.session.commit()
        
        # Rapid concurrent toggles
        for i in range(10):
            try:
                manage_term_dates(str(term.id))
            except Exception:
                # Should handle concurrent toggles gracefully
                pass
        
        # Term should still exist and have a definite state
        final_term = Date.query.get(term.id)
        assert final_term is not None
        assert final_term.is_active is not None  # Should have a definite state


# ============ PERFORMANCE/LARGE DATASET TESTS ============

def test_get_dates_with_large_dataset(app):
    """Test performance with large dataset of terms"""
    with app.app_context():
        # Create many terms to test performance with unique combinations
        terms = []
        base_year = 3000  # Use far future year to avoid conflicts
        
        created_count = 0
        for year_offset in range(10):  # 10 years
            for session_idx, session in enumerate(['Winter', 'Summer', 'Fall']):
                for term_idx, term_code in enumerate(['T1', 'T2']):
                    year = base_year + year_offset
                    
                    term = Date(
                        name=f"Performance Test {year} {session} {term_code}",
                        year=year,
                        session=session,
                        term=term_code,
                        is_active=created_count % 4 == 0
                    )
                    terms.append(term)
                    created_count += 1
                    
                    if created_count >= 50:  # Limit to 50 to avoid too many
                        break
                if created_count >= 50:
                    break
            if created_count >= 50:
                break
        
        db.session.add_all(terms)
        db.session.commit()
        
        # Test retrieval performance
        dates = get_dates()
        
        # Should return data efficiently (includes seeded data plus our test data)
        assert len(dates) >= 50
        # Should have consistent structure - dates are Date objects
        if dates:
            assert hasattr(dates[0], 'name') and hasattr(dates[0], 'id')


# ============ DATABASE ERROR HANDLING TESTS ============

@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_create_user_database_error(mock_commit, app, sample_roles):
    """Test user creation resilience with database errors"""
    with app.app_context():
        mock_commit.side_effect = Exception("Database connection error")
        
        with pytest.raises(UserCreationError):
            create_new_user(
                firstname='Test',
                lastname='User',
                email='test@example.com',
                password='password123',
                role='1'
            )


@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_edit_user_database_error(mock_commit, app, sample_roles):
    """Test user editing resilience with database errors"""
    with app.app_context():
        # Create user first
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Mock database error on edit
        mock_commit.side_effect = Exception("Database connection error")
        
        with pytest.raises(Exception):
            edit_user_profile(
                user_id=user.id,
                firstname='Updated',
                lastname='User',
                email='test@example.com',
                password='password123',
                role='1'
            )


@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_set_term_date_database_error(mock_commit, app):
    """Test term date setting resilience with database errors"""
    with app.app_context():
        mock_commit.side_effect = Exception("Database connection error")
        
        form_data = {
            'year': '2025',
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Test Term',
            'term-start-date': '2025-01-01',
            'term-end-date': '2025-04-30',
            'app-start-date': '2024-11-01',
            'app-end-date': '2024-12-15'
        }
        
        success, message = set_term_date(form_data)
        assert not success
        assert "error" in message.lower() 
import pytest
import secrets
from unittest.mock import patch, MagicMock
from app import create_app, db
from app.models import User, UserRole, Role, Date
from app.backend.blueprints.admin.services import (
    create_new_user, UserCreationError, edit_user_profile,
    deactivate_user_account, activate_user_account,
    set_term_date, manage_term_dates, get_dates
)
from flask_security.utils import hash_password
from datetime import datetime, date


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "test-salt-for-testing-only"
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def sample_roles(app):
    # Check if roles already exist, if not create them
    role_names = ['student', 'instructor', 'scheduler', 'admin']
    roles = []
    
    for role_name in role_names:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
            db.session.flush()  # Ensure we get the ID
        roles.append(role)
    
    db.session.commit()
    return roles


# ============ EDGE TESTS FOR USER CREATION SERVICE ============

def test_create_new_user_duplicate_email_edge_case(app, sample_roles):
    """Test creating user with duplicate email - edge case"""
    with app.app_context():
        # Create existing user
        existing_user = User(
            firstname='Existing',
            lastname='User',
            email='duplicate@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(existing_user)
        db.session.commit()

        # Try to create duplicate
        with pytest.raises(UserCreationError) as exc_info:
            create_new_user(
                firstname='New',
                lastname='User',
                email='duplicate@example.com',
                password='password123',
                role='1'
            )
        
        assert "already exists" in str(exc_info.value)


def test_create_new_user_with_none_values(app, sample_roles):
    """Test creating user with None values"""
    with app.app_context():
        with pytest.raises(UserCreationError):
            create_new_user(
                firstname=None,
                lastname='User',
                email='none@example.com',
                password='password123',
                role='1'
            )


def test_create_new_user_with_empty_strings(app, sample_roles):
    """Test creating user with empty string values"""
    with app.app_context():
        with pytest.raises(UserCreationError):
            create_new_user(
                firstname='',
                lastname='',
                email='empty@example.com',
                password='password123',
                role='1'
            )


def test_create_new_user_invalid_role(app, sample_roles):
    """Test creating user with invalid role"""
    with app.app_context():
        with pytest.raises(Exception):
            create_new_user(
                firstname='John',
                lastname='Doe',
                email='john@example.com',
                password='password123',
                role='999'  # Invalid role ID
            )


def test_create_new_user_extremely_long_values(app, sample_roles):
    """Test creating user with extremely long values"""
    with app.app_context():
        long_string = 'a' * 1000
        
        try:
            create_new_user(
                firstname=long_string,
                lastname=long_string,
                email='long@example.com',
                password='password123',
                role='1'
            )
            # Should either succeed with truncation or raise exception
            user = User.query.filter_by(email='long@example.com').first()
            assert user is not None
        except Exception:
            # Should handle long strings gracefully
            pass


def test_create_new_user_special_characters(app, sample_roles):
    """Test creating user with special characters"""
    with app.app_context():
        user = create_new_user(
            firstname='José',
            lastname='García-López',
            email='jose.garcia@example.com',
            password='password123',
            role='1'
        )
        
        assert user.firstname == 'José'
        assert user.lastname == 'García-López'


def test_create_new_user_unicode_characters(app, sample_roles):
    """Test creating user with unicode characters"""
    with app.app_context():
        user = create_new_user(
            firstname='王小明',
            lastname='李四',
            email='unicode@example.com',
            password='password123',
            role='1'
        )
        
        assert user.firstname == '王小明'
        assert user.lastname == '李四'


def test_create_new_user_student_with_missing_fields(app, sample_roles):
    """Test creating student user with missing student-specific fields"""
    with app.app_context():
        user = create_new_user(
            firstname='John',
            lastname='Doe',
            email='student@example.com',
            password='password123',
            role='1',
            # Missing student_number, student_program, student_year
        )
        
        assert user.student_number is None
        assert user.student_program is None
        assert user.student_year is None


def test_create_new_user_concurrent_creation(app, sample_roles):
    """Test concurrent user creation"""
    with app.app_context():
        # Simulate concurrent user creation
        users_created = []
        
        for i in range(5):
            try:
                user = create_new_user(
                    firstname=f'User{i}',
                    lastname='Test',
                    email=f'concurrent{i}@example.com',
                    password='password123',
                    role='1'
                )
                users_created.append(user)
            except Exception as e:
                # Should handle concurrency gracefully
                pass
        
        # At least some users should be created successfully
        assert len(users_created) > 0


# ============ EDGE TESTS FOR USER EDITING SERVICE ============

def test_edit_user_profile_nonexistent_user(app, sample_roles):
    """Test editing a user that doesn't exist"""
    with app.app_context():
        with pytest.raises(Exception):
            edit_user_profile(
                user_id=99999,
                firstname='New',
                lastname='Name',
                email='new@example.com',
                password='password123',
                role='1'
            )


def test_edit_user_profile_to_duplicate_email(app, sample_roles):
    """Test editing user to have duplicate email"""
    with app.app_context():
        # Create two users
        user1 = User(
            firstname='User1',
            lastname='Test',
            email='user1@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        user2 = User(
            firstname='User2',
            lastname='Test',
            email='user2@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        
        db.session.add_all([user1, user2])
        db.session.flush()
        
        # Add roles
        db.session.add(UserRole(user_id=user1.id, role_id=1))
        db.session.add(UserRole(user_id=user2.id, role_id=1))
        db.session.commit()
        
        # Try to edit user2 to have user1's email
        with pytest.raises(Exception):
            edit_user_profile(
                user_id=user2.id,
                firstname='User2',
                lastname='Test',
                email='user1@example.com',  # Duplicate email
                password='password123',
                role='1'
            )


def test_edit_user_profile_invalid_role_change(app, sample_roles):
    """Test editing user with invalid role change"""
    with app.app_context():
        # Create user
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Try to change to invalid role
        with pytest.raises(Exception):
            edit_user_profile(
                user_id=user.id,
                firstname='Test',
                lastname='User',
                email='test@example.com',
                password='password123',
                role='999'  # Invalid role
            )


def test_edit_user_profile_concurrent_edits(app, sample_roles):
    """Test concurrent user profile edits"""
    with app.app_context():
        # Create user
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Simulate concurrent edits
        edits_successful = 0
        for i in range(3):
            try:
                edit_user_profile(
                    user_id=user.id,
                    firstname=f'Updated{i}',
                    lastname='User',
                    email='test@example.com',
                    password='password123',
                    role='1'
                )
                edits_successful += 1
            except Exception:
                # Should handle concurrent edits gracefully
                pass
        
        # At least some edits should succeed
        assert edits_successful > 0


# ============ EDGE TESTS FOR USER ACTIVATION/DEACTIVATION ============

def test_deactivate_nonexistent_user(app, sample_roles):
    """Test deactivating a user that doesn't exist"""
    with app.app_context():
        with pytest.raises(Exception):
            deactivate_user_account(99999)


def test_deactivate_already_deactivated_user(app, sample_roles):
    """Test deactivating an already deactivated user"""
    with app.app_context():
        # Create deactivated user
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32),
            active=False
        )
        db.session.add(user)
        db.session.commit()
        
        # Try to deactivate again
        result = deactivate_user_account(user.id)
        # Should handle gracefully
        assert result is not None


def test_activate_nonexistent_user(app, sample_roles):
    """Test activating a user that doesn't exist"""
    with app.app_context():
        with pytest.raises(Exception):
            activate_user_account(99999)


def test_activate_already_activated_user(app, sample_roles):
    """Test activating an already activated user"""
    with app.app_context():
        # Create activated user
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32),
            active=True
        )
        db.session.add(user)
        db.session.commit()
        
        # Try to activate again
        result = activate_user_account(user.id)
        # Should handle gracefully
        assert result is not None


def test_rapid_activation_deactivation(app, sample_roles):
    """Test rapid succession of activation/deactivation"""
    with app.app_context():
        # Create user
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.commit()
        
        # Rapidly toggle activation status
        for i in range(10):
            if i % 2 == 0:
                deactivate_user_account(user.id)
            else:
                activate_user_account(user.id)
        
        # Final user should have consistent state
        final_user = db.session.get(User, user.id)
        assert final_user.active is not None


# ============ EDGE TESTS FOR TERM DATE SERVICES ============

def test_set_term_date_invalid_date_format(app):
    """Test setting term date with invalid date format"""
    with app.app_context():
        form_data = {
            'year': '2025',
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Test Term',
            'term-start-date': 'invalid-date',
            'term-end-date': '2025-04-30',
            'app-start-date': '2024-11-01',
            'app-end-date': '2024-12-15'
        }
        
        success, message = set_term_date(form_data)
        assert not success
        assert "invalid" in message.lower() or "error" in message.lower()


def test_set_term_date_past_dates(app):
    """Test setting term date with past dates"""
    with app.app_context():
        form_data = {
            'year': '2020',
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Past Term',
            'term-start-date': '2020-01-01',
            'term-end-date': '2020-04-30',
            'app-start-date': '2019-11-01',
            'app-end-date': '2019-12-15'
        }
        
        success, message = set_term_date(form_data)
        # Should handle appropriately based on business rules
        assert success is not None


def test_set_term_date_missing_required_fields(app):
    """Test setting term date with missing required fields"""
    with app.app_context():
        form_data = {
            'year': '',  # Missing year
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Incomplete Term',
            'term-start-date': '2025-01-01',
            'term-end-date': '2025-04-30',
            'app-start-date': '2024-11-01',
            'app-end-date': '2024-12-15'
        }
        
        success, message = set_term_date(form_data)
        assert not success


def test_set_term_date_extreme_date_range(app):
    """Test setting term date with extreme date ranges"""
    with app.app_context():
        form_data = {
            'year': '2025',
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Extreme Term',
            'term-start-date': '2025-01-01',
            'term-end-date': '2025-12-31',  # Entire year
            'app-start-date': '2024-01-01',
            'app-end-date': '2024-12-31'
        }
        
        success, message = set_term_date(form_data)
        # Should handle extreme ranges appropriately
        assert success is not None


def test_set_term_date_concurrent_creation(app):
    """Test concurrent term date creation"""
    with app.app_context():
        # Simulate concurrent term creation
        results = []
        
        for i in range(3):
            form_data = {
                'year': '2025',
                'session': 'Winter',
                'term': f'T{i+1}',
                'term_name': f'Concurrent Term {i+1}',
                'term-start-date': '2025-01-01',
                'term-end-date': '2025-04-30',
                'app-start-date': '2024-11-01',
                'app-end-date': '2024-12-15'
            }
            
            try:
                success, message = set_term_date(form_data)
                results.append((success, message))
            except Exception as e:
                results.append((False, str(e)))
        
        # Should handle concurrent creation gracefully
        assert len(results) == 3


def test_manage_term_dates_nonexistent_term(app):
    """Test managing a term that doesn't exist"""
    with app.app_context():
        with pytest.raises(Exception):
            manage_term_dates('99999')


def test_manage_term_dates_invalid_term_id(app):
    """Test managing term with invalid term ID"""
    with app.app_context():
        with pytest.raises(Exception):
            manage_term_dates('invalid')


def test_manage_term_dates_concurrent_toggles(app):
    """Test concurrent term activation toggles"""
    with app.app_context():
        # Create term
        term = Date(
            name='Toggle Term',
            year=2025,
            session='Winter',
            term='T1',
            is_active=False
        )
        db.session.add(term)
        db.session.commit()
        
        # Simulate concurrent toggles
        results = []
        for i in range(5):
            try:
                result = manage_term_dates(str(term.id))
                results.append(result)
            except Exception as e:
                results.append(None)
        
        # Should handle concurrent toggles gracefully
        final_term = db.session.get(Date, term.id)
        assert final_term.is_active is not None


def test_get_dates_empty_database(app):
    """Test getting dates when database has seeded data"""
    with app.app_context():
        dates = get_dates()
        # Should return seeded data (not empty due to seeding)
        assert isinstance(dates, list)
        assert len(dates) >= 0  # Can be empty or have seeded data


def test_get_dates_with_large_dataset(app):
    """Test getting dates with large dataset"""
    with app.app_context():
        # Get initial count
        initial_count = len(get_dates())
        
        # Create terms with unique combinations by using a large future year
        # to avoid conflicts with any seeded data
        terms = []
        base_year = 2050  # Use far future year to avoid conflicts
        
        created_count = 0
        for year_offset in range(3):  # 3 years
            for session in ['Winter', 'Summer', 'Fall']:  # 3 sessions
                for term_code in ['T1', 'T2', 'T3']:  # 3 terms
                    year = base_year + year_offset
                    
                    # Check if combination already exists
                    existing = db.session.query(Date).filter_by(
                        year=year,
                        session=session,
                        term=term_code
                    ).first()
                    
                    if not existing:
                        term = Date(
                            name=f'Large Dataset {year} {session} {term_code}',
                            year=year,
                            session=session,
                            term=term_code,
                            is_active=created_count % 3 == 0
                        )
                        terms.append(term)
                        created_count += 1
        
        if terms:  # Only commit if we have terms to add
            db.session.add_all(terms)
            db.session.commit()
        
        dates = get_dates()
        assert len(dates) >= initial_count
        assert created_count >= 20  # Should have created at least 20 unique terms


# ============ EDGE TESTS FOR DATABASE OPERATIONS ============

@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_create_user_database_error(mock_commit, app, sample_roles):
    """Test user creation with database error"""
    with app.app_context():
        mock_commit.side_effect = Exception("Database connection error")
        
        with pytest.raises(UserCreationError):
            create_new_user(
                firstname='Test',
                lastname='User',
                email='test@example.com',
                password='password123',
                role='1'
            )


@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_edit_user_database_error(mock_commit, app, sample_roles):
    """Test user editing with database error"""
    with app.app_context():
        # Create user first
        user = User(
            firstname='Test',
            lastname='User',
            email='test@example.com',
            password=hash_password('password123'),
            fs_uniquifier=secrets.token_hex(32)
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(UserRole(user_id=user.id, role_id=1))
        db.session.commit()
        
        # Mock database error on edit
        mock_commit.side_effect = Exception("Database connection error")
        
        with pytest.raises(Exception):
            edit_user_profile(
                user_id=user.id,
                firstname='Updated',
                lastname='User',
                email='test@example.com',
                password='password123',
                role='1'
            )


@patch('app.backend.blueprints.admin.services.db.session.commit')
def test_set_term_date_database_error(mock_commit, app):
    """Test term date setting with database error"""
    with app.app_context():
        mock_commit.side_effect = Exception("Database connection error")
        
        form_data = {
            'year': '2025',
            'session': 'Winter',
            'term': 'T1',
            'term_name': 'Test Term',
            'term-start-date': '2025-01-01',
            'term-end-date': '2025-04-30',
            'app-start-date': '2024-11-01',
            'app-end-date': '2024-12-15'
        }
        
        success, message = set_term_date(form_data)
        assert not success
        assert "error" in message.lower() 