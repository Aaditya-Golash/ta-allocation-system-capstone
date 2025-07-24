import pytest
import secrets
import io
import re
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

# Checks if the user is notified of the email
def test_forgot_password_email_confirm(client):

    response = client.post('/reset', data={'email': 'superuser@gmail.com'})
    
    assert response.status_code == 200
    assert b"Instructions to reset your password have been sent to" in response.data

# Checks to see if the email is actually sent
def test_password_sends_email(client):
    with mail.record_messages() as outbox:
        response = client.post('/reset', data={'email': 'superuser@gmail.com'}, follow_redirects=True)

        assert response.status_code == 200
        assert b"Instructions to reset your password have been sent to" in response.data

        assert len(outbox)  == 1
        assert outbox[0].subject == 'Password reset instructions'
        assert outbox[0].recipients == ['superuser@gmail.com']

# Checks if the reset page loads properly with the token
def test_reset_password_page_loads_with_valid_token(client, app):
    with app.app_context():
        with mail.record_messages() as outbox:
            client.post('/reset', data={'email': 'superuser@gmail.com'})
            assert len(outbox) == 1
            email_body = outbox[0].body

    match = re.search(r'http://[^/]+/reset/([a-zA-Z0-9_.-]+)', email_body)
    assert match is not None, "Could not find reset token in email body"
    token = match.group(1)

    response = client.get(f'/reset/{token}')

    assert response.status_code == 200
    assert b"Set a New Password" in response.data

# Checks that the new passwords validate properly
def test_reset_password_fails_with_validation_errors(client, app):
    with app.app_context():
        with mail.record_messages() as outbox:
            client.post('/reset', data={'email': 'superuser@gmail.com'})
            assert len(outbox) == 1
            email_body = outbox[0].body

    match = re.search(r'http://[^/]+/reset/([a-zA-Z0-9_.-]+)', email_body)
    assert match is not None, "Could not find reset token in email body"
    token = match.group(1)

    # --- Test case 1: Non-matching passwords ---
    response = client.post(f'/reset/{token}', data={
        'password': 'NewValidPassword1!',
        'password_confirm': 'SomethingElse!'
    })
    assert response.status_code == 200
    assert b"Passwords do not match" in response.data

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
        with mail.record_messages() as outbox:
            client.post('/reset', data={'email': 'superuser@gmail.com'})
            assert len(outbox) == 1
            email_body = outbox[0].body

    match = re.search(r'http://[^/]+/reset/([a-zA-Z0-9_.-]+)', email_body)
    assert match is not None, "Could not find reset token in email body"
    token = match.group(1)
    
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