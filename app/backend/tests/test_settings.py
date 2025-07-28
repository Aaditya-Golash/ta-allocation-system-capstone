import pytest
from flask import url_for
from flask_security.utils import verify_password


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