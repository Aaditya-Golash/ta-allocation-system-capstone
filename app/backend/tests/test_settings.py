import pytest
from flask import url_for
from flask_security.utils import verify_password
import io, requests



def test_change_password_success(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)

    response = client.post("/settings", data={
        "form_type": "password_form",
        "old_password": "dummyhash1",
        "new_password": "NewPass123!",
        "confirm_password": "NewPass123!"
    }, follow_redirects=True)

    assert b"Password changed successfully" in response.data
    user = user.__class__.query.get(user.id)  # refresh
    assert verify_password("NewPass123!", user.password)


def test_change_password_mismatch(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)


    response = client.post("/settings", data={
        "form_type": "password_form",
        "old_password": "dummyhash1",
        "new_password": "NewPass123!",
        "confirm_password": "WrongConfirm123!"
    }, follow_redirects=True)

    assert b"New passwords do not match" in response.data


def test_change_password_incorrect_old(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)


    response = client.post("/settings", data={
        "form_type": "password_form",
        "old_password": "WrongOldPassword",
        "new_password": "NewPass123!",
        "confirm_password": "NewPass123!"
    }, follow_redirects=True)

    assert b"Old password incorrect" in response.data


def test_change_password_weak_password(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)


    response = client.post("/settings", data={
        "form_type": "password_form",
        "old_password": "dummyhash1",
        "new_password": "weakpass",  # fails regex
        "confirm_password": "weakpass"
    }, follow_redirects=True)

    assert b"Password must contain at least one digit" in response.data


def test_change_password_same_password(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)
    
    response = client.post("/settings", data={
        "form_type": "password_form",
        "old_password": "dummyhash1",
        "new_password": "dummyhash1",
        "confirm_password": "dummyhash1"
    }, follow_redirects=True)

    assert b"New password cannot be the same as the old password" in response.data


def test_update_profile_success(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
            "email": user.email,
            "password": 'dummyhash1'
        }, follow_redirects=True)


    response = client.post("/settings", data={
        "form_type": "profile_form",
        "firstname": "Updated",
        "lastname": "User",
        "email" : "abc@gmail.com",
        "theme": "Dark"
    }, follow_redirects=True)

    assert b"Profile updated successfully" in response.data
    updated_user = user.__class__.query.get(user.id)
    assert updated_user.firstname == "Updated"
    assert updated_user.lastname == "User"
    assert updated_user.email == "abc@gmail.com"
    assert updated_user.theme == "Dark"


def test_update_profile_duplicate_email(client, sample_users):
    user1 = sample_users['student']
    user2 = sample_users['instructor']

    client.post("/login", data={
        "email": user1.email,
        "password": 'dummyhash1'
    }, follow_redirects=True)

    response = client.post("/settings", data={
        "form_type": "profile_form",
        "firstname": "Test",
        "lastname": "Test",
        "email": user2.email,  # trying to use another user's email
        "theme": "Light"
    }, follow_redirects=True)

    assert b"Email is already in use. Please use a different one." in response.data


def test_profile_picture_upload_success(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
        "email": user.email,
        "password": "dummyhash1"
    }, follow_redirects=True)

    small_image = io.BytesIO(b"x" * (500 * 1024))  # 500KB
    small_image.name = "small.png"

    response = client.post("/settings", data={
        "form_type": "profile_form",
        "firstname": "Test",
        "lastname": "Student",
        "email": "student_updated@example.com",
        "theme": "Light",
        "profile_photo": (small_image, "small.png")
    }, content_type='multipart/form-data', follow_redirects=True)

    assert b"Profile updated successfully" in response.data


def test_profile_picture_upload_too_large(client, sample_users):
    user = sample_users['student']
    client.post("/login", data={
        "email": user.email,
        "password": "dummyhash1"
    }, follow_redirects=True)

    large_image = io.BytesIO(b"x" * (3 * 1024 * 1024))  # 3MB
    large_image.name = "large.png"

    response = client.post("/settings", data={
        "form_type": "profile_form",
        "firstname": "Test",
        "lastname": "Student",
        "email": "student_updated@example.com",
        "theme": "Light",
        "profile_photo": (large_image, "large.png")
    }, content_type='multipart/form-data', follow_redirects=True)

    assert b"File too large. Maximum size is 2MB." in response.data


def test_nginx_413_response():
    url = "http://nginx/settings"
    big_file = b"x" * (11 * 1024 * 1024)  # 11MB to trigger Nginx 413
    files = {
        "profile_photo": ("huge.png", big_file, "image/png"),
        "form_type": (None, "profile_form"),
        "firstname": (None, "Test"),
        "lastname": (None, "Student"),
        "email": (None, "test@example.com"),
        "theme": (None, "Light")
    }

    response = requests.post(url, files=files)
    print(response.text)
    assert response.status_code == 413
    assert "413 Request Entity Too Large" in response.text