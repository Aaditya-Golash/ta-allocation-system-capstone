import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import verify_password
from flask_login import current_user
from app.extensions import security, mail


# Checks to see if the page itself loads
def test_forgot_password_page_loads(client):
    response = client.get('/reset')
    assert response.status_code == 200
    assert b"Forgot Your Password?" in response.data

# Checks to see if the email is actually sent
def test_forgot_password_sends_email(client):

    response = client.post('/reset', data={'email': 'frostwolf2421@gmail.com'})
    
    assert response.status_code == 200
    assert b"Instructions to reset your password have been sent to" in response.data

# Checks if the reset page loads properly with the token
def test_reset_password_page_loads_with_valid_token(client, app):
    with app.app_context():
        user = security.datastore.find_user(email="superuser@gmail.com")
        token = security.recoverable_util.generate(user)

    response = client.get(f'/reset/{token}')
    assert response.status_code == 200
    assert b"Set a New Password" in response.data

# Checks that the new passwords validate properly
def test_reset_password_fails_with_validation_errors(client, app):
    with app.app_context():
        user = security.datastore.find_user(email="superuser@gmail.com")
        token = security.recoverable_util.generate(user)

    # --- Test case 1: Non-matching passwords ---
    response = client.post(f'/reset/{token}', data={
        'password': 'NewValidPassword1!',
        'password_confirm': 'SomethingElse!'
    })
    assert response.status_code == 200
    assert b"Passwords must match" in response.data

    # --- Test case 2: Password that fails the Regexp validator ---
    response = client.post(f'/reset/{token}', data={
        'password': 'weak',
        'password_confirm': 'weak'
    })
    assert response.status_code == 200
    assert b"Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character." in response.data

# Checks if the password reset really did work
def test_reset_password_succeeds_with_valid_data(client, app):
    with app.app_context():
        user = security.datastore.find_user(email="superuser@gmail.com")
        token = security.recoverable.generate(user)
    
    new_password = "MyNewSecurePassword123!"
    response = client.post(f'/reset/{token}', data={
        'password': new_password,
        'password_confirm': new_password
    })

    assert response.status_code == 302
    assert response.location == '/login'

    with app.app_context():
        updated_user = db.session.get(User, 1)
        assert verify_password(new_password, updated_user.password) is True