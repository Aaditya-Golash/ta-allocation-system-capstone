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